# Acquisition server

Say your instruments are plugged into a lab computer and you want to run the study from your laptop. The lab computer runs the server, talks to the instruments, and saves the `.bvr` there. Your laptop sends commands and gets a stream for the plots. This works the same way when both apps are on one computer.

--8<-- "includes/diagrams/acquisition-server.html"

## Running the server

The Monitor and Configurator can find or start a local server for you. If you're running the acquisition computer headless, you can start it yourself with:

```bash
bioview-server --local
```

The default TCP ports are **8998** for commands and **8999** for display data. Set `--control-port` and `--data-port` if you need different ones.

| Option | Who can connect |
| --- | --- |
| `--allow loopback` | Clients on this computer. |
| `--local` or `--allow local` | Clients on this computer and clients with private network addresses. |
| `--allow ask` (default) | Clients on this computer connect automatically. Other clients need approval on the acquisition computer. |
| `--allow any` | Any client can connect without an approval prompt. |
| `--trust HOST` | With `--allow ask`, the specified address or hostname can connect without a prompt. |

Use `--exit-when-idle N` to close the server after N seconds with no clients or window claims. See [Application Lifetimes](launching.md) for how the apps share a server.

## Client sessions

Open two Monitors on the same server. If you initialize a device group from one, both see the new state the next time they ask for status. Each window can still choose its own plots. The server gives each session a control socket, a display socket, and a command thread that sends replies back to the window that asked.

## Device backends

The server reads each group in your `.bvi`, looks up its registered backend, and starts that group in a separate process. The backend handles the driver and defines the sources. It gives the server a common set of operations and timestamped sample chunks, so adding a device doesn't require another control protocol or recorder. The server can also discover devices before a study initializes them. [Adding a device backend](backend/adding-a-backend.md)

### Backend IPC

When the server calls `initialize()` or `start_streaming()`, the backend object queues the request for its child process and returns the result. [Interprocess communication](../data-flow/ipc.md)

## Initialization and Stop

**Initialize** gets each group ready. **Start** sends requests to the ready groups in parallel. If one fails to start, the server stops the groups that started and reports the failure. When recording, it opens the file once all participating groups report success.

On **Stop**, the server fixes a common end time and gives active streams a bounded wait to reach it. It then pauses the groups and finalizes the file. [Start and Stop sequence](../data-flow/control.md#start-and-stop)

## Data fan-out

The display sender takes chunks from one queue and forwards them to connected clients. The writer reads from a separate queue and saves all recording streams into one file. So a plot can miss an update without that display drop putting a gap in the recording. [Streaming and recording](../data-flow/streaming.md)
