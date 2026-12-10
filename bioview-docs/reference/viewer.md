# Offline signal processing

The Viewer applies the selected stages to each plotted channel. When you save a [processed recording](bvr-format.md#processed-recordings), it runs the same chain on every device and writes the result to a new file.

## Stage order

Enabled stages run in this order, regardless of when you switched them on:

--8<-- "includes/diagrams/viewer-pipeline.html"

| Stage | Why it runs here |
|---|---|
| Repair (unwrap, despike) | Phase jumps and spikes can distort later filtering, so repair runs first. |
| Detrend | Remove the baseline before frequency filtering. |
| Mains removal, filter | Before downsampling, so cutoffs are entered against the rate the recording was made at. |
| Rectify | After filtering, since rectifying first folds the spectrum. |
| Smooth | Reduce short-term variation before transforms and downsampling. Smoothing alone is not an anti-alias guarantee. |
| Transform | Differentiation amplifies high-frequency noise, so smoothing runs first. |
| Downsample | Reduce the rate after stages that use the original sampling frequency. |
| Normalize | Last, so it describes what is finally drawn. |

Filters run zero-phase by default (forwards and backwards), so a filtered trace stays
aligned with the event markers drawn over it.

## Event markers

Two kinds of event are drawn as vertical lines, each with its own switch under
**Events** in the toolbar, and listed in time order in the inspector's Events tab: **User events**, marked with Mark Event during the run (solid,
shown by default), and **System events**, the device-parameter changes made
while recording, such as a gain change (dashed, hidden by default).

## Devices at different rates

One chain can be impossible for some devices: a 60 Hz band-pass is ordinary at
2 kHz and above Nyquist for a 100 Hz device recorded beside it. The chain editor
checks every device as it is edited and names the ones a setting cannot run on;
the preview waits until the chain can run on at least one device.

## Lost samples

--8<-- "includes/diagrams/viewer-gaps.html"

A record's sample index places it on the device's time axis. When the index
identifies missing samples, the Viewer leaves them missing: the trace breaks where
they would have been, and everything after a gap stays at its true time. Each
unbroken stretch is processed on its own, so no filter runs across a gap; a
stretch too short for the chain is left out and the status line says how many
were. A processed save keeps the same stretches and gaps. Loss before a backend
counts samples may only appear in its warnings; see [audio capture loss](microphone.md#capture-and-loss).

## Clock drift

The Viewer draws samples at the device's nominal rate, starting at its first
sample. Each record also has a timestamp from the backend's timing source.
Comparing those timestamps with the sample count reveals clock drift.

The Viewer reports drift when the difference exceeds a millisecond and is
larger than the timestamp scatter explains. Its notes give the estimated drift
in parts per million and how early or late the last samples appear. The common
recording window does not remove differences between device clocks.
