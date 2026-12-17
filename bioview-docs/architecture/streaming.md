# Streaming and recording

If you save RF data at 10 kHz, you rarely need every one of those samples on the screen. BioView gives each backend a save stream for the recorder and a display stream for connected Monitors. You can lower the display rate and keep the saved signal at the rate you chose for analysis.

--8<-- "includes/diagrams/streaming.html"

For a USRP, receive workers first put raw buffers into a per-radio Rx queue
(depth 8), and the processing worker aligns and demodulates them. BIOPAC and
microphone groups have their own acquisition workers. All use
`AcquisitionWorker.deliver` to hand off save and display chunks.

The server starts one `BvrWriter` for the run and writes every group's save stream into a single file. If you're running the Monitor remotely, you'll see the saved path in the Monitor even though the file lives on the acquisition computer.

## Chunks

The queues count chunks. With default USRP buffering at 1 MS/s, one receive buffer covers roughly 40 ms. That gives you a sense of the time involved when a log reports a dropped buffer.

The wire payload is
`[Total Length (4)][Header Length (4)][JSON header][raw float32 data]`. The
header carries the ordered list of source descriptors, one per row, so the
client can route each row to the right plot without relying on a global
ordering agreed in advance.

Display samples are serialized as float32 to limit network traffic. Compared
with float64, this halves the sample payload. Recordings store float32 rows
for every device: USRP rows are computed in float32, and BIOPAC converts the
doubles `mpdev` returns as each chunk is built. Each record's flags state its
type, so a reader still opens older float64 files.

## Bounded queues and drop policy

Say the disk stalls for a moment while the sensors keep running. A queue can absorb a short stall, but an unlimited backlog would keep using more memory and put you further behind. Each queue has a fixed capacity, with a rule for what it drops when it's full.

| Queue | Depth | Policy |
| --- | --- | --- |
| Rx (raw buffers, per radio) | 8 | Wait briefly, then drop new. Blocking here stalls `recv` and turns a processing backlog into a UHD overflow. |
| Save (per group) | 64 | Wait briefly, then drop new. Recorded data matters, so a short disk stall is worth absorbing. |
| Save (shared, to the recorder) | 256 | Wait up to a second, then drop new. |
| Display (per group) | 16 | Evict oldest. Only the newest chunk is useful; queuing behind stale data only adds latency. |
| Data (shared, to the client) | 32 | Evict oldest. |

`put_or_drop` and `put_drop_oldest` in `bioview.utils.queues` report whether
they accepted the incoming chunk. A display queue can accept a new chunk
after evicting an old one, so a successful enqueue can still skip a display update.

Each saved chunk carries the index of its first sample. If a later chunk
arrives after a drop, the difference in indices exposes the gap. See
[Overhead](../guarantees/overhead.md) for the implications for timing and loss.

### What crossing a process costs

`multiprocessing.Queue` pickles each item and writes it to a pipe from a feeder
thread: it copies, it does not share memory. Data is therefore reduced before it
leaves the backend. For one USRP group with 2 receive channels at 1 MS/s and 16
Tx–Rx pairs saved as amplitude and phase:

| Stream | Where | Rate |
| --- | --- | --- |
| Raw IQ, complex64 | Rx thread → demodulator, in-process `queue.Queue` | 16 MB/s |
| Save rows, 32 × 10 kHz float32 | backend → recorder, `mp.Queue` | 1.28 MB/s |
| Display rows, 32 × 1 kHz float32 | server → each client, TCP | 128 kB/s |

The per-group save and display queues are also `mp.Queue`, although both of
their ends run in the backend process.

## What the recorded rate is

The recording is fed from the save stream, before display decimation:

```
recorded rate = sample_rate / save_downsample_factor
```

At the USRP defaults (`sample_rate` 1 MHz, `save_downsample_factor` 100) that is 10 kHz. The
plots run at `sample_rate / (save_downsample_factor * display_downsample_factor)`, 1 kHz at the default `display_downsample_factor`
of 10, which does not change what is recorded. A BIOPAC group records at
`sample_rate / save_downsample_factor`; a microphone records every sample.

The `.bvr` header records the resulting sampling rate for each device, allowing
the time axis to be reconstructed without access to the original decimation
settings.

## The recording window

Your devices can take different amounts of time to start. The server waits for all of them, sets `t0` and opens the file. The writer trims anything before `t0`, and each device keeps its own sample spacing. That gives you a common window even if the devices use independent clocks.

--8<-- "includes/diagrams/recording-window.html"

Stop fixes one end time before pausing any group. The server waits for data
covering that end, up to its recording-end timeout. A group that does not
deliver enough data can end early, and the server logs a warning.

For a fixed-length routine, each device has a saved-sample budget of
`round(duration × fs)`. Gaps and early device failure can still leave missing
data. See [the .bvr format](../reference/bvr-format.md#one-window-for-every-device).

## Display decimation

If you widen the display window, the Monitor works out how many points it would need at that source's `display_rate`. Above 2,000 points it averages groups of consecutive samples, carrying any partial group into the next update.

For BIOPAC, every acquired sample reaches the display, so the advertised display
rate is the sample rate. Its `display_downsample_factor` sets chunk size rather
than thinning the displayed samples.

## Pausing and restarting

Stopping acquisition keeps the client's data connection open. Its receiver
idles until data resumes.

Workers run as threads inside each backend process. Most are built during
initialization and started paused, so Start resumes them rather than creating
new threads. The microphone rebuilds its capture resources for each run: its
PortAudio stream opens at Start and closes at Stop.

??? note "Why threads start before acquisition resumes"

    All worker threads are started before any is resumed. `Thread.start()` waits
    for the new thread to be scheduled. Starting one while UHD receive and
    transmit calls are already competing for the GIL can delay that startup and
    prevent the backend from answering `START_STREAMING` in time.
