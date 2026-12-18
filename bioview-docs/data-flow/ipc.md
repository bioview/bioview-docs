# Interprocess communication

When the server calls `start_streaming()` on a backend object, that object queues a request. The matching `_start_streaming()` runs inside the child process and talks to the instrument.

## Requests and replies

| Queue | What crosses the process boundary |
| --- | --- |
| `command_queue` | A `BackendCommand`, arguments and a request ID, from the server to one backend. |
| `response_queue` | The request ID, response type and result or error, from that backend to the server. |
| `progress_queue` and `fault_queue` | Action progress and asynchronous device faults for server status reports. |

The server matches replies by request ID and can hold a reply for another request. If the child exits, the parent can report its exit code. If it hangs, the error names the group and operation. The normal wait is 10 s, with 150 s for Initialize, 5 s for Start and 15 s each for Stop and Disconnect. [Client network timeouts](../reference/protocol.md#timeouts)

A live parameter update changes the parent's metadata and queues `UPDATE_RUNNING_PARAMETER`. The server can return the source list while the child is still applying the setting.

## Samples and their consumers

| Producer | Shared queue | Consumer |
| --- | --- | --- |
| `SaveForwarder` | `save_data_queue` | `BvrWriter` writes the recording. |
| `DisplayWorker` | `data_queue` | The data sender forwards frames and their ordered source descriptors to clients. |

The group buffers samples locally before forwarding them. For example, USRP demodulation runs in the device process so only the reduced rows need to be serialized across the boundary. [Queue depths and drop policies](../architecture/streaming.md#bounded-queues-and-drop-policy)
