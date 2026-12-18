# Safety

A hardware driver can fail in the middle of a run, the GUI process might have issues, things might go wrong because a backend doesn't handle device disconnection well... Life happens!

![](https://images.prismic.io/sketchplanations/aKcd1qTt2nPbakv6_SP939-Murphy%E2%80%99sLaw.png?auto=format,compress)

To make sure things are not totally screwed because of this, we make each device backend runs in its own process, so one crash does only stops that group's stream but everything else keeps chugging along just fine. Further, even if the GUI process crashes, the data recorder lives as part of the server process so your data will still be saved!

| What went wrong | What you can expect |
| --- | --- |
| A group fails at Start | The server stops the groups that started and reports the failure before opening the recording. |
| A child exits or hangs | The parent reports the exit or times out the operation. During a run, the Monitor polls for faults. Check the affected device's last saved sample to see where its data ended. |
| A write fails | The writer reports a recording fault. The Monitor can still receive display samples through its separate path. |
| The last client disconnects | A surviving server stops the run and finalizes its file. With another client still connected, the run can continue. |
| The server exits | The Monitor detects the loss and can offer to restart a local server. Initialize your devices again before starting a new run. See [what survives a crash](integrity.md#what-survives-a-crash). |

## Unit Tests

Our unit tests are written to record known signals from simulated devices, then check the channel identities, sample counts and timestamps in the file. They also cover late Stop in timed runs, hung or exited children, write failures and recovery from an incomplete final record. To measure delay on your own hardware, feed the same event to both instruments and [check their alignment](synchronicity.md#check-alignment).
