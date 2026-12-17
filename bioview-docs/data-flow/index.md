# Data Flow

Try following what happens when you press **Start**. The command goes from the Monitor to the server over TCP (even if they're on the same computer), then to each device through a process queue. The samples come back through queues too. The saved stream goes to disk, and the display stream comes back to your Monitor over TCP.

--8<-- "includes/acquisition-flow.html"

## Follow a command

**Initialize** creates a backend process for each admitted group. **Start** tells the initialized groups to acquire data. The [client–server control path](control.md) follows these commands from the window to the server and explains when the client receives a reply. The [IPC path](ipc.md) shows how the server dispatches each group's work and identifies its response.

## Follow a sample

Take a USRP sampling at 1 MHz. With a save divisor of 100, each saved row comes out at 10 kHz. A display divisor of 10 gives you 1 kHz per display row. If two Monitors connect to the same server, each one can choose its own plots from that display stream.

[Streaming and recording](../architecture/streaming.md) follows a chunk through the queues and shows how the writer handles the recording window and missing samples. After acquisition, the [Viewer](../apps/viewer.md#preprocessing) reads the saved samples and processes each continuous segment at its recorded rate.
