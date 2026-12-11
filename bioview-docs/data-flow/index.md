# Data Flow

A running study crosses two boundaries. TCP connects the Monitor to the server, even when both run on one computer. On the acquisition computer, process queues connect the server to each device backend. Only the display stream crosses TCP on its way back to the Monitor.

--8<-- "includes/acquisition-flow.html"

## Follow a command

**Initialize** creates a backend process for each admitted group. **Start** tells the initialized groups to acquire data. The [client–server control path](control.md) follows these commands from the window to the server and explains when the client receives a reply. The [IPC path](ipc.md) shows how the server dispatches each group's work and identifies its response.

## Follow a sample

Consider a USRP sampling at 1 MHz with a save divisor of 100 and a display divisor of 10. Its processing worker produces 10,000 saved samples per second per row and 1,000 display samples per second per displayed row. The server writes the first stream to disk and sends the second to connected Monitors. Each window selects its own plots.

[Streaming and recording](../architecture/streaming.md) follows a chunk through the queues and shows how the writer handles the recording window and missing samples. After acquisition, the [Viewer](../apps/viewer.md#preprocessing) reads the saved samples and processes each continuous segment at its recorded rate.
