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

### Inter-process communication

The server and each backend for device groups run in separate processes. This is useful when a driver has a bad day, but it also means the server has to send a message when it wants a device to do something. For example, calling Start on the server's backend object queues a request. The child process takes that request and actually starts the instrument.

### Requests and replies

Each group has queues in both directions. You can use their names to follow a request through the code.

| Queue | What goes through it |
| --- | --- |
| `command_queue` | The operation, its arguments and a request ID, from the server to one backend. |
| `response_queue` | The result or error, with the same request ID, from that backend to the server. |
| `progress_queue` and `fault_queue` | Updates such as progress on a device action or a fault during acquisition. The server picks these up for status reports. |

The request ID matters when replies arrive out of order. The server can set a reply aside until the request it belongs to comes looking for it. If a child exits, the server can report its exit code. If a driver call hangs, the server gives up waiting and names the group and operation in its error.

Most commands get **10 seconds** between the server and the backend. Initialize gets **150 seconds**, Start gets **5**, and Stop and Disconnect get **15** each. A Monitor waiting on the server has its own [network timeouts](../protocol/protocol.md#timeouts), which is worth keeping in mind when the only thing you see at first is "timed out."

Live parameter changes take a slightly different path. For example, the server can update its metadata and return the current list of sources while the hardware is still applying a gain change.

### Samples and their consumers

Each group buffers samples before handing them to the server. The save forwarder puts chunks into `save_data_queue` for the recording writer. The display worker puts frames and their source labels into `data_queue` for connected clients. Splitting them here means a slow plot and a slow disk can each have their own policy for what to keep.

Crossing a process boundary means serializing the samples. When a device needs to reduce raw buffers (for example, by demodulating a radio signal), it does that in its own process. The server gets the resulting rows without having to copy every raw sample across. [Queue depths and drop policies](streaming.md#bounded-queues-and-drop-policy)

### Initialization and Stop

**Initialize** gets each group ready. **Start** sends requests to the ready groups in parallel. If one fails to start, the server stops the groups that started and reports the failure. When recording, it opens the file once all participating groups report success.

On **Stop**, the server fixes a common end time and gives active streams a bounded wait to reach it. It then pauses the groups and finalizes the file. [Start and Stop sequence](../data-flow/control.md#start-and-stop)

### Data fan-out

The display sender takes chunks from one queue and forwards them to connected clients. The writer reads from a separate queue and saves all recording streams into one file. So a plot can miss an update without that display drop putting a gap in the recording. [Streaming and recording](../data-flow/streaming.md)
