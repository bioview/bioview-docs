# Streaming and recording

Say you want to save a signal at 10 kHz so you can work with it later. You probably want the live plot to stay responsive, too (especially if you've opened rather a lot of plots). Each backend supplies a save stream and a display stream. Where the backend supports a separate display rate, you can send fewer points to the Monitor while keeping the rate you wanted on disk.

--8<-- "includes/diagrams/streaming.html"

The backend does the device-specific work before handing off the samples. For example, radio buffers are aligned and demodulated in their own process, while an audio input can supply captured rows directly. The acquisition computer brings all the save streams together in one `.bvr` for the run.

## Chunks

Samples move in blocks called **chunks**. A chunk is a group of samples, so “eight chunks” tells you how many blocks can queue up, while the chunk size and sample rate tell you how much time that represents.

A display frame comes with a little JSON header that lists the sources in row order. That lets the Monitor tell which plot gets which samples. The sample values themselves are float32, which uses half the bytes of float64. Current recordings also use float32, and the reader checks the record flags when opening older float64 files. [TCP framing](../protocol/protocol.md) · [Recording format](../protocol/bvr-format.md)

## Bounded queues and drop policy

The instruments can keep sending data while the disk catches up or the plots do a particularly large redraw. The queues absorb short bursts, up to their fixed capacities. What happens once they're full depends on where the samples were headed. The writer gives the queued data a little longer to make it to disk. On screen, a newer update is usually what you want to see.

| Queue | Capacity (chunks) | When full |
| --- | ---: | --- |
| Raw USRP receive, per radio | 8 | Wait up to 100 ms, then drop the incoming chunk. |
| Save, per group | 64 | Wait up to 100 ms, then drop the incoming chunk. |
| Save, shared | 256 | Wait up to 1 s, then drop the incoming chunk. |
| Display, per group and shared | 16 and 32 | Try to evict the oldest chunk. |

If the writer receives a later chunk after a drop, the sample indices can show a gap. For example, 100 missing indexed samples at 1 kHz leave a 100 ms gap. The next chunk still has its own timestamp, so it doesn't slide backward to fill the hole. A drop confined to the display queue skips a plot update without removing samples from the save stream. [Overhead](../guarantees/overhead.md)

### What crossing a process costs

A multiprocessing queue copies the data as it serializes each chunk. For a sense of the cost, here are the rates for two radio receive channels at 1 MS/s and 16 Tx/Rx pairs with amplitude and phase.

| Stream | Example rate |
| --- | ---: |
| Raw complex64 samples within the backend | 16 MB/s |
| 32 float32 rows at 10 kHz to the writer | 1.28 MB/s |
| 32 float32 rows at 1 kHz to each Monitor | 128 kB/s |

## What the recorded rate is

For USRP and BIOPAC, the save rate is `sample_rate / save_downsample_factor`. For example, a USRP at 1 MHz with a save divisor of 100 writes 10 kHz. A display divisor of 10 takes that to 1 kHz for the Monitor. A microphone saves and displays at the input's negotiated rate. If you're building a time axis after the run, use each device's saved rate from the `.bvr` header.

## The recording window

Your instruments can take different amounts of time to start. The server waits for every participating group to start, then sets `t0`. The writer trims any earlier samples. Each device keeps its own sample spacing, so its first retained sample can fall slightly after `t0`.

--8<-- "includes/diagrams/recording-window.html"

When you press **Stop**, the server chooses one end time and waits briefly for the active streams to reach it. A stalled group can still end early. For a timed routine, the writer accepts at most `round(duration × fs)` samples per row. That's how a two-second routine at 1 kHz stays capped at 2,000 samples, even if Stop arrives late. [Recording window fields](../protocol/bvr-format.md#one-window-for-every-device)

## Display decimation

Once the samples reach the Monitor, it has one more decision to make. If a visible trace would need more than 2,000 points, it averages adjacent samples and carries any partial group into the next update. That lets you look at a longer interval without asking the plot to draw every point. BIOPAC sends every acquired sample to the display path and uses its `display_downsample_factor` to set the chunk size.

## Pausing and restarting

If you stop to adjust your setup, the data connection stays open for the next **Start**. Most backend workers are created at Initialize and wait paused until they're needed. A microphone opens its PortAudio stream at Start and releases it at Stop.

??? note "Why workers start paused"

    Starting a Python thread waits for it to be scheduled. Starting the workers first keeps busy UHD calls from competing for the GIL before all the worker threads are ready.
