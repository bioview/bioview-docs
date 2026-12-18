# Synchronicity

BioView places every device on one recording timeline while preserving its saved sampling rate. After all participating groups report a successful start, the acquisition server sets the common origin, `t0`. The writer trims earlier samples and stores each retained chunk's first-sample time relative to that origin. For a manual Stop, the server fixes a common end before asking any group to stop. It waits up to three seconds for groups already delivering data to cover that end. An instrument that falls silent can end early.

## What a backend supplies

A backend declares its saved sampling rate and submits two values with each block of samples. `sample_idx` counts the first sample in the block, in saved samples per channel. `t_wall` gives the acquisition time of that sample in Unix seconds. For example, a 100-sample block at 1 kHz spans 100 ms. Stamping its arrival as its first sample's time would assign the block's entire acquisition delay to the signal.

The writer uses these fields to place chunks relative to `t0` and preserve gaps. A new instrument uses the same writer and has no need to coordinate with other backends. Its hardware-specific job is to establish the relationship between its sample clock and the acquisition computer's clock. See [Adding a Device Backend](../architecture/backend/adding-a-backend.md#stream-data).

| Backend | Source of the first-sample time |
| --- | --- |
| USRP | Radio stream epoch and sample index when available. Radios configured with a common frequency reference and pulse-per-second signal can also align their hardware clocks. |
| BIOPAC | In buffered acquisition, a sample-clock estimate derived from host arrival times, sample counts and the configured latency correction. Polling estimates the first sample from the chunk arrival and duration. |
| Microphone | PortAudio's ADC capture timestamp mapped to host time, with an estimate from input latency and block duration when capture timing is unavailable. |

## Check alignment

`bioview.formats.sync_report(run)` reports start and end skew, timestamp jitter and estimated clock drift for a recording opened with `open_bvr`. These measurements describe the recorded clocks. To measure physical timing across instruments, record the same observable edge on both inputs and compare its position. A fixed delay in one instrument can shift the signal even when its timestamps are regular.

![](https://quickbirdstudios.com/wp-content/uploads/2018/06/2bh9cg.jpg)