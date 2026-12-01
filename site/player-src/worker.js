// Web worker that runs the 6502.ts emulation core (MIT). The same as
// Cartwright's emulator.worker.ts, which mirrors 6502.ts's own worker: the
// package does not publish a ready-made one.
import { RpcProvider } from 'worker-rpc';
import * as backendModule from '6502.ts/lib/web/stella/service/worker/EmulationBackend';

let EmulationBackend = backendModule;
while (typeof EmulationBackend !== 'function' && EmulationBackend && 'default' in EmulationBackend) {
  EmulationBackend = EmulationBackend.default;
}

let port = null;
let portPending = null;

const rpc = new RpcProvider((message, transfer) => {
  if (port) port.postMessage(message, transfer || []);
  else postMessage(message, transfer);
  if (portPending) {
    port = portPending;
    port.onmessage = (e) => rpc.dispatch(e.data);
  }
  portPending = null;
});

rpc.error.addHandler((e) => console.log(e ? e.message : 'unknown rpc error'));

self.onmessage = (e) => {
  if (!port) rpc.dispatch(e.data);
};

rpc.registerRpcHandler('/use-port', (newPort) => {
  if (!(port || portPending)) {
    portPending = newPort;
    return Promise.resolve();
  }
  return Promise.reject('RPC already switched to message port');
});

new EmulationBackend(rpc).startup();
