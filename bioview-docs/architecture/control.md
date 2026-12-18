# Client–server control

Open two Monitors on the same server and press **Initialize** in one of them. That window gets the reply, but both can see the device state change. The devices belong to the server, and each window asks it for the latest status. This is also why a change you make from one window can show up in another (even if nobody over there pressed anything).

## Establish the session

There are two connections. The Monitor first asks the server to identify itself on the **control port** (8998 by default). It then introduces itself with the BioView protocol identifier, version and client details. The server checks whether the client is compatible and whether it's allowed to connect.

Once the server accepts, the Monitor opens a second socket on the **data port** the server advertised (usually 8999). That socket carries plot updates. It can be busy receiving samples while the control connection is asking for status or sending a Stop request. If you're implementing a client, the exchange starts with `DISCOVER_SERVERS` and `CONNECT_SERVER`. See [TCP messages and framing](../protocol/protocol.md) for the exact fields.

## Initialize the groups

Initialization can take a few seconds, especially when a driver has work to do before an instrument can open. The server acknowledges **Initialize** right away, then discovers instruments, checks which groups it can start, and creates their backend processes one at a time. Once those processes are up, it asks them to initialize in parallel.

Meanwhile, the Monitor polls `GET_DEVICE_STATUS` to find out which groups are ready, which sources they have, and whether any failed. This is why an acknowledgment to the initial request can arrive while the device status still says **Connecting**.

## Start and Stop

--8<-- "includes/diagrams/start-streaming.html"

**Start** waits for the initialized groups to start acquiring. If you asked to record and they all start successfully, the server sets a common start time and opens the file. If there's a problem with the file, you may still see the live signal. For a run you intend to keep, check the recording path and any warnings in the Start reply or the Monitor log. A convincing-looking plot is easy to get attached to.

**Stop** fixes an end time and gives the save stream a short chance to reach it. Then the server pauses the groups and finalizes the file. It leaves the display connection open so the next run can use it.

For what happens inside the acquisition computer between the command and the instrument, see [Interprocess communication](ipc.md).
