# Acquisition server

The server runs on the computer connected to your instruments. It controls device groups, streams samples to the Monitor, and writes the `.bvr` on that computer. The default ports are TCP 8998 for commands and 8999 for display data.

--8<-- "includes/diagrams/acquisition-server.html"

To start a headless server that accepts connections from the local network, run:

```bash
bioview-server --local --control-port 8998 --data-port 8999
```

Use `--allow loopback` for this computer only, `--allow ask` (the default) to prompt for nonlocal clients, or `--allow any` to accept without a prompt. `--local` is shorthand for `--allow local`, which admits loopback and private addresses. `--trust HOST` admits a particular address or hostname. If you set `--exit-when-idle N`, the server exits after N seconds with no clients or [window claims](launching.md#keeping-the-server-alive).

## Client sessions

Open a second Monitor while the first is initializing and it can still connect. Each `ClientSession` has a pair of sockets and a command thread. The thread keeps the requesting session in thread-local storage so each reply goes to the right window.

Device state is shared across sessions. If one Monitor initializes a group, the other sees the result through `GET_DEVICE_STATUS`. Plot layout belongs to the window.

## Device backends

Each admitted group runs its registered `BACKEND_CLASS` in a subprocess. A USRP group can contain several radios. BIOPAC is limited to one group per server. The server can discover devices before initializing them, and a BIOPAC group can supply its DLL path when it connects. [Adding a device backend](backend/adding-a-backend.md)

### Backend IPC

Calling `initialize()` or `start_streaming()` on the server's backend object sends a request to the actual device process. [Interprocess communication](../data-flow/ipc.md)

## Initialization and Stop

At Start, the server brings up the initialized groups together. If one fails, it stops the groups that started and reports the failure. On Stop, it fixes the recording end, gives active streams a bounded time to reach it, then pauses the groups and finalizes the file. [Start and Stop sequence](../data-flow/control.md#start-and-stop)

## Data fan-out

One thread sends samples from the shared display queue to connected clients. A separate writer takes samples from the save queue. You can lower a USRP's display rate while keeping its recording rate. [Streaming and recording](streaming.md)
