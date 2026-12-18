# Recording file format (.bvr)

A `.bvr` holds the samples, settings and timing for one run. The server writes one file with separate records for each device. If you're building a time axis, use the saved rate `fs` in each device's header.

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

The header identifies the file as `bioview-raw`. Read the final magic and length to locate the trailer. If a run was interrupted, a valid header lets the reader open every complete record it can find. Without the trailer, end time, annotations and parameter history may be missing. [What survives a crash](../guarantees/integrity.md#what-survives-a-crash)

## Why records, not one matrix

Say your USRP saves at 10 kHz and your BIOPAC saves at 1 kHz. Each chunk identifies its device, so both rates can stay intact in one file.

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

For a gap, compare `sample_idx` with `prev_sample_idx + prev_n_samples` for the same device. A positive difference counts missing samples after the acquisition counter advanced. A loss that happened earlier, such as a PortAudio overflow, can show up only in the logs.

To align devices, use `t_offset_us`, the first sample's acquisition time relative to `t0`. Comparing it with `sample_idx / fs` can reveal a rate mismatch or drift. See [how each backend timestamps samples](../guarantees/synchronicity.md#what-a-backend-supplies).

## One window for every device

Once every group starts, the server sets `t0` and the writer trims earlier samples. Each device keeps its own sampling grid, so the first retained samples can have different timestamps.

--8<-- "includes/diagrams/recording-window.html"

When you press **Stop**, the server picks an end time before pausing the groups. It waits up to the recording-end timeout for groups already sending samples to reach that time. The writer counts the samples it cuts outside the window as `trimmed_samples`. A group that stops sending early can leave a shorter trace, and the server logs a warning.

A timed routine sets the end to `t0 + duration` and caps each device at `round(duration × fs)` saved samples per row. Missing samples still leave gaps.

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

The server adds annotations when it receives `MARK_EVENT` and logs parameter changes as it applies them.

## Processed recordings

**Save processed** writes a new `.bvr` using the chain on every channel. It processes contiguous segments separately and preserves the gaps. The header records the source file, the applied chain and each device's resulting `fs`.

If a setting is incompatible with a device's rate (say a 60 Hz filter on data saved at 100 Hz), the Viewer copies that device's original rows and rate into the output. It records the reason in the device header and reports the affected device after saving.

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
