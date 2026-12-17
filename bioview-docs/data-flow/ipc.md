# Interprocess communication

When you're following a call in code, notice which process you're in. The server has a Python object for each group. Call `start_streaming()` on that object and it sends a request to the child process, where `_start_streaming()` actually talks to the device.

## Requests and replies

| Direction | Queue | Contents |
| --- | --- | --- |
| Server → one backend | `command_queue` | A `BackendCommand`, an argument dictionary and a request ID |
| One backend → server | `response_queue` | The request ID, a response type and the result or error message |
| One backend → server | `progress_queue` and `fault_queue` | Action progress and asynchronous device faults, collected for status reports |

Each backend has its own response queue. The parent matches replies by request ID and can temporarily hold a reply for a different outstanding request. If a child exits during a request, the parent can report the exit code. If a request times out, the error identifies the group and the operation.

If a child stops answering, the ordinary backend wait is 10 seconds. Initialization gets 150 seconds, Start gets 5, and Stop and Disconnect get 15 each. When you're diagnosing a timeout, check who was waiting. These limits apply between the server and a child. [Client network timeouts](../reference/protocol.md#timeouts)

A live parameter change takes a shorter path. The parent updates its local metadata and enqueues `UPDATE_RUNNING_PARAMETER` for the child. The server can return the source list before the driver finishes applying the setting.

## Samples and their consumers

| Producer in a backend | Shared output queue | Consumer in the server |
| --- | --- | --- |
| `SaveForwarder` | `save_data_queue` | `BvrWriter` writes the device's rows at the saved rate. |
| `DisplayWorker` | `data_queue` | The data sender forwards samples and their ordered source descriptors to connected clients. |

Samples first go into small queues within the group. The forwarders then put them on the two shared server queues above. Crossing a process boundary means serializing the data. A USRP does the demodulation before that step, so the raw buffers stay with the backend and the reduced rows cross to the server. [Queue depths and drop policies](../architecture/streaming.md#bounded-queues-and-drop-policy)
