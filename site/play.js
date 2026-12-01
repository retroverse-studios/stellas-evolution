// A game page's player: the television, the console's switches and the
// sound, wired to site/player (StellaPlayer, 6502.ts). The page says which
// cartridge on the television's element:
//   <div class="tv" id="tv" data-rom="../downloads/x.bin" data-type="vanilla_4k"
//        data-worker="../site/player/worker.js">
(function () {
  var tv = document.getElementById('tv');
  var cover = document.getElementById('cover');
  var power = document.getElementById('power');
  var status = document.getElementById('status');
  var reset = document.getElementById('reset');
  var select = document.getElementById('select');
  var diff = document.getElementById('diff');
  var sound = document.getElementById('sound');
  if (!window.StellaPlayer) {             // the player's script did not arrive
    power.disabled = true;
    status.textContent = 'The player did not load. Reload the page to try again.';
    return;
  }
  var player = window.StellaPlayer.mount({
    canvas: tv.querySelector('canvas'),
    rom: tv.dataset.rom,
    type: tv.dataset.type,
    worker: tv.dataset.worker,
    keys: tv
  });

  power.addEventListener('click', function () {
    power.disabled = true;
    status.textContent = 'Loading...';
    player.start().then(function () {
      cover.hidden = true;
      [reset, select, diff].forEach(function (b) { b.disabled = false; });
      player.leftDifficulty(diff.getAttribute('aria-pressed') === 'true');
      player.sound(soundOn);
      tv.focus();
    }).catch(function (e) {
      power.disabled = false;
      status.textContent = 'The emulator could not start: ' + e.message;
    });
  });

  // RESET and SELECT are held while the button is down, as on the console,
  // and for a tenth of a second at least: the game reads them once a frame,
  // and a quick click could fall between two reads.
  function hold(button, set) {
    var since = 0, isDown = false;
    function down(e) { e.preventDefault(); if (!isDown) { isDown = true; since = Date.now(); set(true); } }
    function up() {
      if (!isDown) return;
      isDown = false;
      setTimeout(function () { set(false); }, Math.max(0, 100 - (Date.now() - since)));
      tv.focus();
    }
    button.addEventListener('pointerdown', down);
    button.addEventListener('pointerup', up);
    button.addEventListener('pointerleave', up);
    button.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') down(e); });
    button.addEventListener('keyup', function (e) { if (e.key === ' ' || e.key === 'Enter') up(); });
  }
  hold(reset, player.reset);
  hold(select, player.select);

  // The left difficulty switch stays where it is put, A or B.
  diff.addEventListener('click', function () {
    var a = diff.getAttribute('aria-pressed') !== 'true';
    diff.setAttribute('aria-pressed', String(a));
    diff.textContent = 'LEFT DIFFICULTY: ' + (a ? 'A' : 'B');
    player.leftDifficulty(a);
    tv.focus();
  });

  // The sound, on or off, remembered for the next visit where the browser allows.
  var soundOn = true;
  try { soundOn = localStorage.getItem('stellas-evolution-sound') !== 'off'; } catch (e) {}
  function setSound(on) {
    soundOn = on;
    player.sound(on);
    sound.textContent = on ? 'SOUND ON' : 'SOUND OFF';
    sound.classList.toggle('off', !on);
    try { localStorage.setItem('stellas-evolution-sound', on ? 'on' : 'off'); } catch (e) {}
  }
  setSound(soundOn);
  sound.addEventListener('click', function () {
    setSound(!soundOn);
    if (cover.hidden) tv.focus();
  });
  tv.addEventListener('keydown', function (e) {
    if ((e.key === 'm' || e.key === 'M') && !e.repeat) setSound(!soundOn);
  });

  // Keep the arrow keys and Space for the game while the television has focus.
  tv.addEventListener('keydown', function (e) {
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].indexOf(e.key) >= 0) e.preventDefault();
  });
  tv.addEventListener('click', function () { tv.focus(); });
  window.addEventListener('resize', function () { player.resize(); });
})();
