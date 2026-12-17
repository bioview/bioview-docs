# Safety

If a driver crashes halfway through an experiment, you want to know what stopped and what you can still recover. The Monitor, server and device groups run in separate processes. A native driver crash can end its group's stream while the Monitor and other device processes stay up. The file writer lives inside the server, so losing the server interrupts the whole recording.

## When a component fails

| Failure | Observable behavior |
| --- | --- |
| A group fails to start | The server rolls back groups that started successfully. It opens the recording only after all participating groups have started. |
| A device process exits or stops answering | A command to a dead child reports a device error. A command to an unresponsive child times out. During acquisition, the Monitor polls server status and reports group faults. Check the affected device's last recorded sample to establish where its data ends. |
| The disk fills or a write fails | The writer stops and reports a recording fault through server status. The Monitor can still receive display samples on its separate path. Inspect the file to determine how much was saved. |
| A Monitor disconnects | Acquisition can continue while another client remains connected. When the last client disappears, a surviving server stops the orphaned run and finalizes its file. |
| The acquisition server exits | The Monitor detects the lost connection and offers to restart a local server. Devices must be initialized for a new run. Follow [Integrity](integrity.md) to inspect the interrupted file. |

## What the tests exercise

We feed known signals through simulated USRP, BIOPAC and microphone groups, then open the saved file and check what came back. That lets us check channel identity, continuity and timing against the simulated clocks. We also send Stop late in fixed-duration tests to check the sample counts. If you need to know the delay in your physical setup, measure it with a signal that reaches both inputs. [Check alignment](synchronicity.md#check-alignment)

A few tests deliberately make things go wrong. They stop or hang a child, time out a startup, disconnect the server or simulate a full disk. The reader tests give it files with a missing trailer or a truncated last record. We check that BioView reports the fault and that the reader can still open complete records when the header survives.
