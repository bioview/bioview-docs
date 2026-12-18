# Viewer

![BioView Viewer displaying recorded traces and the inspector](../../assets/viewer-showcase.svg)

Once you've collected a recording, you might want to see if the collected data is proper and not corrupted. What you can do is open it in the Viewer and see what happened. This will also show you marked events and annotations, allowing you to jump straight to it. You can choose what signals to plot side by side, and a bunch of pre-processing methods are available to modify the data. As a bonus, you can even export processed data to a separate file which massively reduces the need to do costly processing in tools like MATLAB.

## Opening a recording

Either double-click a `.bvr` file, drag one onto the Viewer window, or use the **Open** button in the Viewer toolbar. The Viewer UI will start with up to six traces displayed. You can change those under **Signals**, and there is a handy **Find a signal** button to look for a channel in a long list. Turn on **Link time** if you want to zoom in on the same interval in every trace. To move around a long run, drag the highlighted interval in the overview. **Fit all** takes you back to the full recording.

## Events

Use the inspector's **Events** list to jump to a marker. The toolbar's **Events** menu controls which vertical lines appear on the plots.

* **User events** are annotations added with **Mark Event**. The Viewer shows them by default as solid lines labelled with the description.
* **System events** record device settings changed during the run, such as gain. Enable them to show dashed lines.

## Preprocessing

Open **Edit chain** or select a stage in the inspector. Try the settings on a trace, then toggle **Preprocessing** to check the effect against the original. Once you have a chain you want to use for every participant, select **Save preset** to save it as JSON and load it in the next recording. Pre-processing can happen in a bunch of stages. Currently, it runs filters before downsampling, so cutoffs are in Hz at the device's recorded rate. The default zero-phase filters run forward and backward to avoid shifting the trace relative to event markers.

The Viewer uses the recorded sample index to place each chunk on the device's time axis. Missing indices leave a break in the trace, with later samples at their original times. Preprocessing is thus done independently on each of the chunks. If a segment is too short, the Viewer skips it and reports that in the status line.

## Clock drift

The Viewer draws each device from its first sample at its nominal rate. It compares the saved chunk timestamps with sample counts to estimate clock drift. The notes report drift in parts per million and how early or late the last samples appear when the difference exceeds 1 ms and is larger than the timestamp scatter. See [Synchronicity](../../guarantees/synchronicity.md#check-alignment) for more details.

## Saving and exporting

| Command | What it writes |
| --- | --- |
| **Save processed** | A new [processed recording](../../protocol/bvr-format.md#processed-recordings), `<name>_Processed.bvr`, beside the original. The chain runs on all channels, and the file keeps the original gaps and records the chain and source file. Devices with incompatible settings are copied unprocessed and listed after saving. |
| **Export CSV** | The plotted channels, as a time column and a value column per channel, for the visible window or the whole recording. |

## Measuring

If a signal looks odd, **Statistics** gives you a quick summary of each plotted channel, and **Spectrum** lets you check where its power sits in frequency. **Details** includes metadata that you may find useful, including device and channel names, sample rates, start time, duration, gaps and the configuration used for that run.

## Using recordings in Python

To make working with Python easier, `.bvr` files can be read without the Viewer, from any Python with BioView installed as follows - 

```python
from bioview.formats import open_bvr

with open_bvr("recordings/P01.bvr") as recording:
    for device in recording.devices:
        print(device.device_id, device.fs, "Hz", device.n_rows, "rows")
        first_row = device.row(0)
```