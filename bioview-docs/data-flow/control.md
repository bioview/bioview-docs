# Client–server control

When you press **Initialize**, the reply goes to your window. The resulting device state lives on the server, so any connected Monitor can see it the next time it asks for status.

## Establish the session

1. Send `DISCOVER_SERVERS` to the control port (8998 by default).
2. Send `CONNECT_SERVER` with the protocol identifier, version and client details. The server checks compatibility and admission before replying `CONNECTED`.
3. Open the display connection on the advertised data port (normally 8999). The command thread and data sender handle the two paths independently.

## Initialize the groups

The client submits the device groups in `INITIALIZE_DEVICES` and gets `DEVICE_CONNECTING` back. The server discovers instruments, checks group restrictions and spawns backend processes one at a time. It then initializes them concurrently. While they open or probe their devices, the client polls `GET_DEVICE_STATUS` for group states, errors and available sources.

## Start and Stop

--8<-- "includes/diagrams/start-streaming.html"

The reply to `START_STREAMING` waits for the groups to start. If you asked to record, the server sets the common start time and opens the file. Check for a recording path in the reply. Live plots can appear even when the writer couldn't open the file.

At `STOP_STREAMING`, the server fixes an end time, gives the save stream a bounded wait to reach it, then pauses the groups and closes the file. The next run can use the same display connection.

For what travels inside the server, see [IPC](ipc.md). For the TCP fields and timeouts, see [TCP messages and framing](../reference/protocol.md).
