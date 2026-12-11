# Viewer

![](/assets/viewer-showcase.svg)

Use the Viewer to inspect signals around a marked event, measure a channel or export data for analysis. Open a recorded `.bvr` file directly on the computer where you want to analyze it.

## Opening a recording

Double-click a `.bvr` file, drag one onto the Viewer window, or use **Open** in
the toolbar. **Recent** lists the last files you opened. From a terminal:

```bash
bioview-viewer session.bvr
```

The Viewer initially plots up to six channels. Select or clear channels under **Signals**, or type part of a channel name in **Find a signal**. Each selected channel has its own trace.

Use **Link time** to pan and zoom all traces together. Drag the highlighted interval in the overview to move through the recording, or select **Fit all** to see its full duration.

## Events

Use the inspector's **Events** list to jump to a marker. The toolbar's **Events** menu controls which vertical lines appear on the plots.

* **User events** are annotations added with **Mark Event**. The Viewer shows them by default as solid lines labelled with the description.
* **System events** record device settings changed during the run, such as gain. Enable them to show dashed lines.

## Preprocessing

Open **Edit chain** or select a stage in the inspector. Preview the result on a trace and toggle **Preprocessing** to compare it with the original. **Save preset** writes the settings to JSON for reuse with another recording.

### Stage order

--8<-- "includes/diagrams/viewer-pipeline.html"

The Viewer runs filters before downsampling, so cutoffs are in Hz at the device's recorded rate. The default zero-phase filters run forward and backward to avoid shifting the trace relative to event markers.

### Devices at different rates

The editor validates the chain against each device. A 60 Hz cutoff is valid at 2 kHz but lies above the 50 Hz Nyquist frequency at 100 Hz. Preview becomes available once the chain can run on at least one device.

## Gaps

--8<-- "includes/diagrams/viewer-gaps.html"

The Viewer uses the recorded sample index to place each chunk on the device's time axis. Missing indices leave a break in the trace, with later samples at their original times. The chain runs separately on each continuous segment. If a segment is too short, the Viewer skips it and reports that in the status line. Loss before the backend advances its counter may appear only in driver warnings. See [Audio capture loss](../reference/microphone.md#capture-and-loss).

## Clock drift

The Viewer draws each device from its first sample at its nominal rate. It compares the saved chunk timestamps with sample counts to estimate clock drift. The notes report drift in parts per million and how early or late the last samples appear when the difference exceeds 1 ms and is larger than the timestamp scatter. See [Synchronicity](../guarantees/synchronicity.md#check-alignment).

## Saving and exporting

| Command | What it writes |
| --- | --- |
| **Save processed** | A new [processed recording](../reference/bvr-format.md#processed-recordings), `<name>_Processed.bvr`, beside the original. The chain runs on all channels, and the file keeps the original gaps and records the chain and source file. Devices with incompatible settings are copied unprocessed and listed after saving. |
| **Export CSV** | The plotted channels, as a time column and a value column per channel, for the visible window or the whole recording. |

## Measuring

* **Statistics** gives per-channel summaries for the plotted channels.
* **Spectrum** shows the power spectrum of a channel.
* **Details** shows what the recording contains: devices, rates, channel names,
  start time, length, gaps and the configuration it was recorded with.

## Using recordings in Python

A `.bvr` can be read without the Viewer, from any Python with BioView installed:

```python
from bioview.formats import open_bvr

with open_bvr("recordings/P01.bvr") as recording:
    for device in recording.devices:
        print(device.device_id, device.fs, "Hz", device.n_rows, "rows")
        first_row = device.row(0)
```

Each device keeps its own sampling rate. [The .bvr format](../reference/bvr-format.md#reading-one)
describes the full interface, including the gaps and events.
