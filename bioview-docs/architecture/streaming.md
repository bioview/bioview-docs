# Streaming and recording

If you're saving radar at 10 kHz, you probably need fewer samples for the live plot. Each backend supplies two streams so you can keep the analysis rate while sending fewer points to the Monitor.

--8<-- "includes/diagrams/streaming.html"

The USRP receive workers queue raw buffers per radio and a processing worker aligns and demodulates them. BIOPAC and microphones have their own capture workers. They all use `AcquisitionWorker.deliver` to hand off chunks. One `BvrWriter` writes every group's save chunks into the same file on the acquisition computer.

## Chunks

A queue holds chunks, which can represent different lengths of time. A raw USRP chunk at the default 1 MS/s, for example, covers roughly 40 ms.

A display frame carries a JSON header and float32 samples. The header lists sources in row order, so the Monitor can match each row to its plot. Float32 cuts the sample payload in half compared with float64. The writer also saves float32 rows, and the reader uses the record flags to handle older float64 recordings. [TCP framing](../reference/protocol.md) · [Recording format](../reference/bvr-format.md)

## Bounded queues and drop policy

If the disk stalls while the instruments keep running, queues give it a little time to catch up. Once they fill, the save path protects the chunks already queued and the display path makes room for a newer update.

| Queue | Capacity | When full |
| --- | ---: | --- |
| Raw USRP Rx, per radio | 8 | Wait up to 100 ms, then drop the incoming chunk. |
| Save, per group | 64 | Wait up to 100 ms, then drop the incoming chunk. |
| Save, shared | 256 | Wait up to 1 s, then drop the incoming chunk. |
| Display, per group and shared | 16 and 32 | Try to evict the oldest chunk. |

The time and index on a saved chunk still refer to the samples it actually contains. If a save chunk drops, the difference between adjacent indices exposes the gap. A successful display enqueue can still mean an older update was evicted. [Overhead](../guarantees/overhead.md)

### What crossing a process costs

A `multiprocessing.Queue` serializes and copies each chunk through a pipe. The USRP reduces its buffers before forwarding them to the server. For two receive channels at 1 MS/s and 16 Tx/Rx pairs with amplitude and phase:

| Stream | Rate |
| --- | ---: |
| Raw complex64 samples, within the backend | 16 MB/s |
| 32 float32 rows at 10 kHz, to the writer | 1.28 MB/s |
| 32 float32 rows at 1 kHz, to each Monitor | 128 kB/s |

## What the recorded rate is

USRP and BIOPAC record at `sample_rate / save_downsample_factor`. For a USRP at the default 1 MHz and divisor 100, that's 10 kHz. The USRP applies `display_downsample_factor` on top of that, giving 1 kHz at its default of 10. Microphones save and display at the negotiated input rate. Read each device's saved rate from the `.bvr` header when building the time axis.

## The recording window

The server sets `t0` once all participating groups start. The writer trims samples earlier than that time, keeping each device's own sample spacing.

--8<-- "includes/diagrams/recording-window.html"

On Stop, the server chooses one end time and waits a bounded interval for active streams to reach it. A stalled group can end early. For a timed routine, the writer accepts at most `round(duration × fs)` samples per device row. [Recording window fields](../reference/bvr-format.md#one-window-for-every-device)

## Display decimation

When a visible trace would exceed 2,000 points, the Monitor averages adjacent display samples and carries partial averages into the next update. BIOPAC advertises the acquisition rate for display because it sends every sample. Its `display_downsample_factor` controls chunk size.

## Pausing and restarting

Stop pauses the backends and leaves the data connection open for the next Start. Most workers are created at Initialize and start paused. The microphone opens and closes its PortAudio stream each run.

??? note "Why workers start paused"

    `Thread.start()` waits for the new thread to be scheduled. Starting every worker before resuming acquisition avoids starting a thread while UHD calls are already competing for the GIL.
