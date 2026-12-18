# Data Flow

Press **Start** and the Monitor sends a TCP command to the server, even when both are on the same computer. The server passes the request to each device process. Samples come back through queues, then go to disk or back to the Monitor for plotting.

--8<-- "includes/acquisition-flow.html"

## Follow a command

**Initialize** creates a backend process for each admitted group. **Start** tells the ready groups to acquire. [Client–server control](control.md) follows the request from the window, and [Interprocess communication](ipc.md) picks it up where the server hands it to the backend.

## Follow a sample

For example, a USRP sampling at 1 MHz with a save divisor of 100 records at 10 kHz. An additional display divisor of 10 brings each display row to 1 kHz. Several Monitors can choose different plots from that stream. [Streaming and recording](../architecture/streaming.md)
