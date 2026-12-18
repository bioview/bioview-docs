# Safety

A native driver can fail in the middle of a run. Each device group runs in its own process, so a driver crash can stop that group's stream while the Monitor and other groups remain up. The recorder lives in the server process. Losing the server interrupts the recording itself.

## When a component fails

| What went wrong | What you can expect |
| --- | --- |
| A group fails at Start | The server stops the groups that started and reports the failure before opening the recording. |
| A child exits or hangs | The parent reports the exit or times out the operation. During a run, the Monitor polls for faults. Check the affected device's last saved sample to see where its data ended. |
| A write fails | The writer reports a recording fault. The Monitor can still receive display samples through its separate path. |
| The last client disconnects | A surviving server stops the run and finalizes its file. With another client still connected, the run can continue. |
| The server exits | The Monitor detects the loss and can offer to restart a local server. Initialize your devices again before starting a new run. See [what survives a crash](integrity.md#what-survives-a-crash). |

## What the tests exercise

The tests record known signals from simulated USRP, BIOPAC and microphone devices, then check the channel identities, sample counts and timestamps in the file. They also cover late Stop in timed runs, hung or exited children, write failures and recovery from an incomplete final record. To measure delay on your own hardware, feed the same event to both instruments and [check their alignment](synchronicity.md#check-alignment).
