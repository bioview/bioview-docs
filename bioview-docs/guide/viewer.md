# The Viewer

Use the Viewer to inspect signals around a marked event, measure a channel or export data for analysis. Open a recorded `.bvr` file directly on the computer where you want to analyze it.

## Opening a recording

Double-click a `.bvr` file, drag one onto the Viewer window, or use **Open** in
the toolbar. **Recent** lists the last files you opened. From a terminal:

```bash
bioview-viewer session.bvr
```

The Viewer initially plots up to six channels. Select or clear channels under **Signals**, or type part of a channel name in **Find a signal**. Each selected channel has its own trace.

Use **Link time** to pan and zoom all traces together. Drag the highlighted interval in the overview to move through the recording, or select **Fit all** to see its full duration. The **Events** list in the inspector takes you directly to a marker.

## Events

Two kinds of event are drawn as vertical lines:

* **User events**: what you marked with **Mark Event** while recording. Solid
  lines, shown by default, labelled with the text you typed.
* **System events**: device settings changed while recording, such as a gain
  change. Dashed, hidden by default; switch them on under **Events** in the toolbar.

## Gaps

Missing samples are displayed as gaps, without interpolation between the
surrounding segments. Such gaps can occur when the recording path drops a chunk.
Subsequent samples retain their original positions on the device's time axis.

## Preprocessing

Open **Edit chain** or select a stage in the inspector. The Viewer applies enabled stages in a fixed order, from repair and filtering through downsampling and normalization. Preview the result on a trace and toggle **Preprocessing** to compare it with the recorded signal. A gap divides the signal into separate segments for processing.

Choose filter cutoffs for each device's recorded rate. For example, a 60 Hz cutoff exceeds the 50 Hz Nyquist frequency of a channel recorded at 100 Hz. The editor identifies devices for which the settings are invalid.

**Save preset** writes the settings to JSON so you can apply the same chain to a later recording. See [Viewer preprocessing](../reference/viewer.md) for the stage order and gap handling.

## Saving and exporting

| Command | What it writes |
| --- | --- |
| **Save processed** | A new recording, `<name>_Processed.bvr`, beside the original, with the chain applied to every channel of every device. It notes which chain was used and which file it came from. A device the chain cannot run on is copied unprocessed and listed after saving. |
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
