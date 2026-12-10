# Safety

The Monitor, acquisition server and device groups run in separate processes. Each group opens its driver in its own child process. If a native driver crashes there, its exit ends acquisition for that group without taking down the Monitor or another group's interpreter. The file writer runs as a thread in the server. Losing the server therefore interrupts the recording for every group.

## When a component fails

| Failure | Observable behavior |
| --- | --- |
| A group fails to start | The server rolls back groups that started successfully. It opens the recording only after all participating groups have started. |
| A device process exits or stops answering | A command to a dead child reports a device error. A command to an unresponsive child times out. During acquisition, the Monitor polls server status and reports group faults. Check the affected device's last recorded sample to establish where its data ends. |
| The disk fills or a write fails | The writer stops and reports a recording fault through server status. The Monitor can still receive display samples on its separate path. Inspect the file to determine how much was saved. |
| A Monitor disconnects | Acquisition can continue while another client remains connected. When the last client disappears, a surviving server stops the orphaned run and finalizes its file. |
| The acquisition server exits | The Monitor detects the lost connection and offers to restart a local server. Devices must be initialized for a new run. Follow [Integrity](integrity.md) to inspect the interrupted file. |

## What the tests exercise

The recording integrity tests feed known signals through simulated USRP, BIOPAC and microphone groups, then reopen the file to check sample identity, continuity and timing. Fixed-duration tests also check sample counts when Stop arrives late. These tests measure alignment against the simulated clocks. A physical instrument's capture delay requires a [measurement on its inputs](synchronicity.md#check-alignment).

Fault-handling tests exercise dead and unresponsive children, startup timeouts, loss of the server connection and a disk-full write error. Reader tests cover missing trailers and truncated records. Together these cases check that the operator can identify a failure and that complete records remain accessible when the file header survives.
