# Recording file format (.bvr)

Open a `.bvr` and you have the samples, the settings used to collect them and the timing needed to compare devices. The binary file starts with the magic bytes `BVR3` and identifies the format as `bioview-raw`. The server writes one file for the whole run.

Use the saved sample rate when you build a time axis. For USRP and BIOPAC it's `sample_rate / save_downsample_factor`. For a microphone it's the rate agreed with the device. The Monitor gets a separate display stream.

## Layout

--8<-- "includes/diagrams/bvr-layout.html"

```
[magic "BVR3"    (4 bytes)]
[Header Length   (4 bytes, big-endian uint32)]
[JSON header]
[record][record]...
[JSON trailer]
[Trailer Length  (8 bytes, big-endian uint64)]
[magic "BVRMETA1" (8 bytes)]
```

If you're writing a reader, check the magic and length at the end of the file to find the trailer. Sample records occupy the region between the header and trailer. This lets the writer keep adding samples as they arrive and write the trailer once when the run closes.

After an interrupted write, the reader needs a valid header and can recover
samples through the last complete record. Samples awaiting a write can be lost.
A missing trailer also means there is no recorded end time, annotation list or
parameter-change history. See [Integrity](../guarantees/integrity.md#what-survives-a-crash).

## Why records, not one matrix

Suppose your USRP saves five rows at 10 kHz and your BIOPAC saves two at 1 kHz. A single sample matrix would require you to pick one rate for all seven rows. A `.bvr` keeps the chunks from each device at its own rate and marks which device produced each one.

??? note "Earlier format"

    `bioview-raw-v2` described one width for all devices. The current format
    stores each device separately so channels with different rates do not need
    to be resampled into a common matrix.

## Header

Written when the recording opens:

* `t0_unix` / `t0_utc` — the absolute recording start. Record and event times
  are offsets from this value. The trailer also retains each device's absolute
  `first_sample_unix`.
* `devices` — the ordered device table. A record's `device_idx` indexes into it.
  Each entry carries `device_id`, `fs` (its save rate), `n_rows`, `dtype`, its
  ordered `sources`, and `pair` when its records are paired. Every device
  records float32; readers still take the type from each record's flags, so
  older files with float64 records open unchanged.
* `device_config` — a snapshot of the device configuration at start.

## Records

Each record is a fixed 24-byte header, little-endian so the sample block needs
no byteswap on x86, followed by its samples:

| field | type | meaning |
|---|---|---|
| `device_idx` | uint16 | index into `header["devices"]` |
| `flags` | uint16 | bit0: float64 samples (else float32); bit1: paired (two components per row) |
| `n_samples` | uint32 | samples **per row** in this record |
| `t_offset_us` | uint64 | µs since `t0_unix`, wall-clock time of the record's first sample |
| `sample_idx` | uint64 | device sample counter of the first sample |

then `n_rows * n_samples` samples, row-major. A paired record carries two
components per row: every row's first component, then every row's second, so it
holds `2 * n_rows` rows. The device's header entry names the two components in
`pair`: a USRP group saves `["amplitude", "phase"]` by default and `["I", "Q"]`
with `save_iq`.

When you see a break in a signal, the sample index tells you how many counted samples are missing. When you compare two instruments, look at the wall-clock offset of each chunk.

* **`sample_idx` is exact.** A record is contiguous with the previous one from
  the same device iff `sample_idx == prev_sample_idx + prev_n_samples`. Any
  positive difference identifies missing samples counted by the acquisition
  path. Loss before that counter advances, such as an audio capture overflow,
  requires separate driver diagnostics.
* **`t_offset_us` is wall clock.** It aligns devices against each other, and
  comparing it against `sample_idx / fs` catches a device that cannot achieve
  its configured rate. The stamp describes the chunk's first sample. Its
  derivation depends on the backend: USRP uses radio timing, BIOPAC estimates
  a sample-clock mapping, and audio uses PortAudio capture timing or a latency
  estimate. It is not simply the time the chunk reached the server.

## One window for every device

The server starts device groups concurrently, then sets `t0` after every
group reports a successful start. The writer trims earlier samples. Retained
samples lie on each device's own sampling grid, so their first timestamps need
not be identical.

--8<-- "includes/diagrams/recording-window.html"

When you press **Stop**, the server picks an end time before pausing the groups. It waits up to the recording-end timeout for groups already sending samples to reach that time. The writer counts the samples it cuts outside the window as `trimmed_samples`. A group that stops sending early can leave a shorter trace, and the server logs a warning.

A fixed-length routine sets the requested end to `t0 + duration` and a per-device
sample budget of `round(duration × fs)`. The budget limits saved samples;
it does not restore missing data or correct physical clock drift.

## Trailer

Written when the recording closes:

* `t_end_offset_us` — session length, as an offset from `t0`.
* `window_us` — the recording's `[start, end]`, as offsets from `t0`.
* `devices` — per-device tallies: `records`, `samples`, `gaps`,
  `dropped_samples`, `trimmed_samples`, `sample_limit`, `achieved_fs`, and
  `first_sample_unix`, the absolute time of the device's first saved sample.
* `param_changes` — system events: every device-parameter change made while
  recording, each at an `offset_us`.
* `Annotations` — user events: every "Mark Event" annotation, each at an
  `offset_us`. A blank one is stored as `Event N`.

Annotations reach the file over the wire: the client sends `MARK_EVENT`, since
the recording lives on the server. Parameter changes need no message — the
server already sees them when it applies them.

## Processed recordings

The Viewer's **Save processed** writes a new `.bvr` with the preprocessing
chain applied to every channel of every device, not just the plotted ones. It is
the same format, with these differences:

* every row holds the processed samples, and each device's `fs` is its rate
  *after* the chain (a downsampling stage lowers it);
* the header gains a `processing` section naming the chain that was applied and
  the file it came from, so a derived recording is never mistaken for a raw one;
* each unbroken stretch is processed on its own, and the gaps between
  stretches are kept.

A 60 Hz band-pass will work on a 2 kHz recording, but it's above Nyquist if the device saved at 100 Hz. For a device with incompatible settings, the Viewer copies its original samples to the new file, preserves its rate and records the reason in its header entry. The Viewer lists the affected device after saving. Your original recording is still available.

## Reading one

`bioview.formats.open_bvr` memory-maps a recording, indexes its records and
reads a row only when it is asked for:

```python
from bioview.formats import open_bvr

with open_bvr("recordings/session.bvr") as recording:
    for device in recording.devices:
        rows = [device.row(i) for i in range(device.n_rows)]
        for segment in device.segments():
            start = device.segment_start(segment)
            print(device.device_id, start, segment.length / device.fs)
```

Each device keeps its own rate and time axis. `device.segments()` gives its
unbroken stretches and `device.segment_start()` where each begins, in seconds
from `t0`; `device.gaps()` lists the breaks between them. `device.clock_fit()`
fits the record stamps against the sample count, and
`bioview.formats.sync_report` tabulates every device's start, end, jitter and
drift from it.
