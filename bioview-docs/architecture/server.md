# Acquisition server

The acquisition computer is where BioView talks to your instruments and writes the `.bvr`. `bioview.server.server.Server` takes commands on TCP port 8998 and sends live display samples on 8999 by default. Connecting from another computer gives you a way to control the run while the file is written on the acquisition computer.

--8<-- "includes/diagrams/acquisition-server.html"

```bash
bioview-server --local --control-port 8998 --data-port 8999
bioview-server --exit-when-idle 20
```

`--allow` sets who may connect: `loopback` (this machine), `local` (this
machine and private addresses), `ask` (the default: this machine silently,
anyone else only if a prompt at the server is answered yes) or `any`. `--local`
is shorthand for `--allow local`, and `--trust HOST` admits one address or
hostname without a prompt. `--exit-when-idle N` retires the server once it has
had neither clients nor live window claims for N seconds.

## Client sessions

Several clients may be connected at once — typically a Monitor and a
Configurator sharing the one server. Each is a `ClientSession` holding its own
control connection, data connection and client info, served by its own command
thread. The accept loop hands a newly admitted client to its thread and
goes straight back to accepting, so a second window can connect while the first
is mid-operation.

Every reply is addressed to the client that asked. The session a thread is
currently serving is held in a `threading.local`, which routes replies correctly
without threading a session argument through every handler.

If you initialize a device in one Monitor, a second Monitor on the same server can see the result. Device settings, status and acquisition state belong to the server. Each window can still arrange its plots independently. Clients learn about shared changes through `GET_DEVICE_STATUS`.

## Device backends

For each admitted group, the server looks up the package registered for the block's type, constructs its `BACKEND_CLASS` and starts a subprocess. A USRP group can own several radios. The BIOPAC backend limits the server to one BIOPAC group. These policies belong to the hardware implementations.

Discovery and acquisition have different lifetimes. The server can list devices before a group is initialized. The USRP and microphone loaders probe their driver bindings at registration. On Windows the BIOPAC backend loads its DLL when connecting, so the study can supply its location. See [Adding a device backend](adding-a-backend.md) for registration and lifecycle requirements.

### Backend IPC

The server retains a parent-side backend object for each group. Methods such as `initialize()` and `start_streaming()` on that object send a request to the group's subprocess. The [IPC reference](../data-flow/ipc.md) describes request IDs, timeouts and shared output queues.

### Starting a stream

The server coordinates Start across the initialized groups and prepares a single recording writer if saving is requested. If a group fails to start, the server requests Stop on the groups that did start and reports the failure to the requesting client. See [the control sequence](../data-flow/control.md#start-and-stop).

## Data fan-out

One thread reads the shared display queue and sends frames to connected clients. A separate writer reads the save queue. That separation lets you use a lower display rate while saving the samples you need for analysis. [Streaming and recording](streaming.md)

## Initialization and Stop

The server tracks each group's initialization result and exposes it through `GET_DEVICE_STATUS`. Stop fixes the recording end, waits a bounded time for samples covering it, then requests Stop from the groups and finalizes the file. The [control path](../data-flow/control.md) traces these operations from the initiating window.
