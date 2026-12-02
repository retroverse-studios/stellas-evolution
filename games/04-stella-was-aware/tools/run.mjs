// Runs a Game 4 ROM in 6502.ts, the emulator the play pages use (from
// site/player-src's node_modules: run `npm install` there once), and fails
// unless every frame after the first few is 262 lines and the ARM code
// never stops on something it can't run.
//
//   node tools/run.mjs build/proto0.bin [--frames N] [--hold right,fire]
//        [--tap left@100-150] [--png out.png] [--shot F]... [--dump out.json]
//        [--switch left_a,right_a] [--select F-G] [--quiet] [--arm-limit N] [--arm-count] [--arm-profile out.json]
//
// --dumps F,G,.. also keeps those frames in the --dump file ("frames").
// --dump saves the last frame as JSON: its pixels (rows of 0xRRGGBB), and
// the 4K of display data the ARM shares with the 6507, for the checks.
//
// Exit code 0: it ran and every frame was 262 lines.
import { createRequire } from 'node:module';
import { deflateSync } from 'node:zlib';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '../../../site/player-src/package.json'));
const unwrap = (m) => m.default ?? m;
const Board = unwrap(require('6502.ts/lib/machine/stella/Board'));
const Config = unwrap(require('6502.ts/lib/machine/stella/Config'));
const CartridgeFactory = unwrap(require('6502.ts/lib/machine/stella/cartridge/CartridgeFactory'));
const CartridgeInfo = unwrap(require('6502.ts/lib/machine/stella/cartridge/CartridgeInfo'));
const { NTSC } = require('6502.ts/lib/machine/stella/tia/palette');

const args = process.argv.slice(2);
const opts = { dumpFrames: [], rom: null, frames: 120, hold: [], taps: [], png: null, shots: [], dump: null, switches: [], selects: [], quiet: false };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--frames') opts.frames = +args[++i];
  else if (a === '--hold') opts.hold = args[++i].split(',');
  else if (a === '--tap') {
    const [button, when] = args[++i].split('@');
    const [from, to] = when.split('-').map(Number);
    opts.taps.push({ button, from, to: to ?? from + 10 });
  } else if (a === '--png') opts.png = args[++i];
  else if (a === '--shot') opts.shots.push(+args[++i]);
  else if (a === '--dump') opts.dump = args[++i];
  else if (a === '--dumps') opts.dumpFrames = args[++i].split(',').map(Number);
  else if (a === '--switch') opts.switches = args[++i].split(',');
  else if (a === '--select') {
    const [from, to] = args[++i].split('-').map(Number);
    opts.selects.push({ from, to: to ?? from + 10 });
  } else if (a === '--quiet') opts.quiet = true;
  else if (a === '--arm-limit') opts.armLimit = +args[++i];
  else if (a === '--arm-count') opts.armCount = true;
  else if (a === '--arm-profile') opts.armProfile = args[++i];
  else opts.rom = a;
}
if (!opts.rom) {
  console.error('usage: node tools/run.mjs ROM [--frames N] [--hold b,..] [--tap b@F-G] [--png file] [--shot F]');
  process.exit(2);
}

// the ARM core's own warnings (it prints them): any is a failure
const armWarnings = [];
const log = console.log;
console.log = (...a) => (String(a[0]).startsWith('thumbulator:') ? armWarnings.push(a.join(' ')) : log(...a));

const rom = new Uint8Array(fs.readFileSync(opts.rom));
const cartridge = await new CartridgeFactory().createCartridge(rom);
const type = CartridgeInfo.describeCartridgeType(cartridge.getType());
const board = new Board(Config.create({ tvMode: 0 }), cartridge);
const video = board.getVideoOutput();
const width = video.getWidth();
const height = video.getHeight();

let trap = null;
const soc = cartridge._soc;
if (soc && soc.trap) soc.trap.addHandler((message) => (trap = message));
// --arm-count: count the ARM's instructions in each call (each Thumb
// instruction is one 16-bit fetch from the cartridge) and report the most
const armCalls = [];
const profile = opts.armProfile ? new Uint32Array(0x4000) : null;
if (opts.armProfile) opts.armCount = true;
if (soc && opts.armCount) {
  const fetch = soc.getRom16;
  let n = 0;
  soc.getRom16 = (address) => {
    n++;
    if (profile) profile[address >>> 1]++;
    return fetch(address);
  };
  const run = soc.run.bind(soc);
  soc.run = (entry) => {
    n = 0;
    const r = run(entry);
    armCalls.push(n);
    return r;
  };
}
// --arm-limit N: stop any ARM call that runs more than N instructions
// (6502.ts allows 500,000), to find how long the ARM code takes
if (soc && opts.armLimit) {
  const thumb = soc._thumbulator;
  const run = thumb.run.bind(thumb);
  thumb.run = () => run(opts.armLimit);
}

video.setSurfaceFactory(() => {
  const pixels = new Uint32Array(width * height);
  const surface = {
    getWidth: () => width,
    getHeight: () => height,
    getBuffer: () => pixels,
    getByteOrder: () => 0,
    fill(v) { pixels.fill(v); return surface; },
  };
  return surface;
});

const WARM_UP = 4;
const captured = [];
// a frame's pixels (rows of 0xRRGGBB) and the display data as it stood
function capture(frame) {
  const rows = [];
  for (let y = 0; y < height; y++) rows.push(Array.from(last.subarray(y * width, (y + 1) * width), (p) => p & 0xffffff));
  const ram = cartridge._displayRam ? Array.from(cartridge._displayRam.subarray(0, 4096)) : [];
  return { frame, rows, ram };
}
let frames = 0;
let line = 0;
let lineAtFrame = 0;
let last = null;
const counts = new Map();
const pngs = [];
video.newFrame.addHandler((surface) => {
  frames++;
  if (frames > WARM_UP) {
    const n = line - lineAtFrame;
    counts.set(n, (counts.get(n) ?? 0) + 1);
  }
  lineAtFrame = line;
  last = new Uint32Array(surface.getBuffer());
  if (opts.dumpFrames.includes(frames)) captured.push(capture(frames));
  if (opts.png && opts.shots.includes(frames)) {
    const file = opts.png.replace(/\.png$/i, '') + `-f${frames}.png`;
    fs.writeFileSync(file, png(last, width, height));
    pngs.push(file);
  }
});

board.boot();
const stick = board.getJoystick0();
const panel = board.getControlPanel();
// a difficulty switch reads true in position B (6502.ts's Pia)
panel.getDifficultySwitchP0().toggle(!opts.switches.includes('left_a'));
panel.getDifficultySwitchP1().toggle(!opts.switches.includes('right_a'));
const select = panel.getSelectSwitch();
const buttons = { left: stick.getLeft(), right: stick.getRight(), up: stick.getUp(), down: stick.getDown(), fire: stick.getFire() };
let error = null;
let seen = -1;
while (frames < opts.frames && !trap) {
  if (frames !== seen) {
    seen = frames;
    for (const [name, b] of Object.entries(buttons))
      b.toggle(opts.hold.includes(name) || opts.taps.some((t) => t.button === name && frames >= t.from && frames < t.to));
    select.toggle(opts.selects.some((t) => frames >= t.from && frames < t.to));
  }
  try {
    board.tick(228);
  } catch (e) {
    error = String(e.message ?? e);
    break;
  }
  if (++line > (opts.frames + 10) * 262 * 2) {
    error = 'no frames: VSYNC is never written';
    break;
  }
}

console.log(`${opts.rom}: ${type}, ${frames} frames`);
if (opts.png && last) {
  fs.writeFileSync(opts.png, png(last, width, height));
  pngs.push(opts.png);
}
for (const p of pngs) if (!opts.quiet) console.log(`picture: ${p}`);
// --arm-profile FILE: how many times each instruction ran, by address
if (profile) {
  const out = [];
  profile.forEach((k, i) => k && out.push([i * 2, k]));
  fs.writeFileSync(opts.armProfile, JSON.stringify(out));
}
if (armCalls.length) {
  const later = armCalls.slice(2);
  const most = Math.max(...later);
  const mean = Math.round(later.reduce((a, b) => a + b, 0) / later.length);
  console.log(`ARM instructions per call: most ${most}, mean ${mean}, first frame ${armCalls[1] ?? 0} (${armCalls.length} calls)`);
  if (process.env.ARM_TOP) {
    const top = armCalls.map((n, i) => [n, i]).sort((x, y) => y[0] - x[0]).slice(0, +process.env.ARM_TOP);
    console.log('busiest calls (instructions@call): ' + top.map(([n, i]) => `${n}@${i}`).join(' '));
  }
}
if (opts.dump && last) {
  const palette = Array.from(NTSC, (p) => p & 0xffffff);   // indexed by colour / 2
  const one = capture(frames);
  fs.writeFileSync(opts.dump, JSON.stringify({ width, height, rows: one.rows, ram: one.ram, palette, frames: captured }));
}
const odd = [...counts.entries()].filter(([n]) => n !== 262);
let ok = true;
if (trap || error) {
  console.log(`FAILED: ${trap ? `the ARM stopped: ${trap}` : error}`);
  ok = false;
} else if (armWarnings.length) {
  console.log(`FAILED: the ARM core warned ${armWarnings.length} times, first: ${armWarnings[0]}`);
  ok = false;
} else if (odd.length) {
  console.log(`FAILED: frames of other lengths (lines x frames): ${odd.map(([n, k]) => `${n} x ${k}`).join(', ')}`);
  ok = false;
} else console.log(`ok: every frame 262 lines`);
process.exit(ok ? 0 : 1);

// a PNG at 4 x 2 per pixel, so the TIA's wide pixels look right
function png(pixels, w, h, sx = 4, sy = 2) {
  const W = w * sx;
  const H = h * sy;
  const raw = Buffer.alloc((W * 3 + 1) * H);
  let o = 0;
  for (let y = 0; y < H; y++) {
    raw[o++] = 0;
    const row = Math.floor(y / sy) * w;
    for (let x = 0; x < W; x++) {
      const p = pixels[row + Math.floor(x / sx)];
      raw[o++] = p & 0xff;
      raw[o++] = (p >> 8) & 0xff;
      raw[o++] = (p >> 16) & 0xff;
    }
  }
  const table = new Int32Array(256).map((_, n) => {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    return c;
  });
  const crc = (buf) => {
    let c = -1;
    for (const b of buf) c = table[(c ^ b) & 0xff] ^ (c >>> 8);
    return (c ^ -1) >>> 0;
  };
  const chunk = (kind, data) => {
    const body = Buffer.concat([Buffer.from(kind, 'ascii'), data]);
    const len = Buffer.alloc(4);
    len.writeUInt32BE(data.length);
    const sum = Buffer.alloc(4);
    sum.writeUInt32BE(crc(body));
    return Buffer.concat([len, body, sum]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(W, 0);
  ihdr.writeUInt32BE(H, 4);
  ihdr[8] = 8;
  ihdr[9] = 2;
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(raw)),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}
