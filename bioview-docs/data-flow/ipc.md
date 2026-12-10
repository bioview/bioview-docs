# Interprocess communication

The server holds a Python object representing each group. Its device command loop runs in a child process with its own interpreter. Calling the parent object's `start_streaming()` sends work across that boundary. In the child, `_start_streaming()` performs the device operation.

## Requests and replies

| Direction | Queue | Contents |
| --- | --- | --- |
| Server → one backend | `command_queue` | A `BackendCommand`, an argument dictionary and a request ID |
| One backend → server | `response_queue` | The request ID, a response type and the result or error message |
| One backend → server | `progress_queue` and `fault_queue` | Action progress and asynchronous device faults, collected for status reports |

Each backend has its own response queue. The parent matches replies by request ID and can temporarily hold a reply for a different outstanding request. If a child exits during a request, the parent can report the exit code. If a request times out, the error identifies the group and the operation.

The default backend wait is 10 s. Initialization allows 150 s, Start 5 s, and Stop and Disconnect 15 s each. These limits apply to the server waiting for one child. The client's [network timeouts](../reference/protocol.md#timeouts) apply to a different boundary.

A live parameter change takes a shorter path. The parent updates its local metadata and enqueues `UPDATE_RUNNING_PARAMETER` for the child. The server can return the source list before the driver finishes applying the setting.

## Samples and their consumers

| Producer in a backend | Shared output queue | Consumer in the server |
| --- | --- | --- |
| `SaveForwarder` | `save_data_queue` | `BvrWriter` writes the device's rows at the saved rate. |
| `DisplayWorker` | `data_queue` | The data sender forwards samples and their ordered source descriptors to connected clients. |

The acquisition worker first delivers samples to bounded queues within its group. The forwarders then put messages on the server's output queues. A multiprocessing queue serializes its payload across the process boundary. For a USRP, raw radio buffers stay in the backend while demodulated rows cross that boundary. [Streaming and recording](../architecture/streaming.md#bounded-queues-and-drop-policy) gives the queue depths and explains which samples can be lost under load.
