# Client–server control

A Monitor button initiates a request to the acquisition server. The server owns the device state, so a second client connected to the same server observes the same group status. Each command reply goes to the window that sent the request.

## Establish the session

The client probes the server's control port (8998 by default) with `DISCOVER_SERVERS`. It then sends `CONNECT_SERVER` with its protocol identifier, version and client details. After checking compatibility and applying its admission policy, the server replies `CONNECTED` and accepts a second connection on the advertised data port (8999 by default). A command thread handles the session's control requests. A separate sender forwards display frames.

## Initialize the groups

1. The client submits the study's device groups with `INITIALIZE_DEVICES`. The server acknowledges the operation with `DEVICE_CONNECTING` and carries out initialization on a worker thread.
2. The server discovers devices, checks group restrictions and starts the admitted backend processes one at a time. It then dispatches their initialization requests concurrently. Each backend opens or probes its instrument and reports its result.
3. The client polls `GET_DEVICE_STATUS` while initialization is pending. When it completes, the server reports connected and unavailable groups, error messages and the available sources. A failed group can be identified before the operator starts a run.

## Start and Stop

--8<-- "includes/diagrams/start-streaming.html"

`START_STREAMING` has a different completion point from Initialize. The server waits for the initialized backends to start. When recording is enabled, it sets the common start time and opens the file after they succeed. The reply includes the recording path when a writer is active and any recording warnings. A window can therefore show a live signal even when saving failed.

At `STOP_STREAMING`, the server fixes the end time, allows a bounded interval for the save stream to reach it, stops the groups and closes the writer. The existing data connection can receive samples from the next run.

The [IPC path](ipc.md) explains the dispatch inside the acquisition computer. For field definitions and client-side timeouts, see [TCP messages and framing](../reference/protocol.md).
