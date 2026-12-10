# The Monitor

Use the Monitor to check a signal before recording, adjust a device during acquisition or mark an event for later analysis. Open the study's `.bvi` file to load its device groups and recording settings. For a worked example, see [Your first recording](first-recording.md).

## Starting the Monitor

* Double-click a `.bvi` file (or choose **Open Experiment** from its right-click
  menu on Windows), or
* start **BioView Monitor** and pick a `.bvi` in the dialog it shows, or
* from a terminal: `bioview study.bvi`.

In the startup dialog, select **Choose file…** to load a configuration. Use **Edit…** to review it, then select **Continue**.

The Monitor starts a BioView server on this computer in the background, or
reuses one that is already running (for example, one a Configurator started).
To record from devices attached to another computer, see
[Recording from another computer](remote.md).

## Command bar

| Control | What it does |
| --- | --- |
| **Initialize** | Connects to every device group in the `.bvi`. If any group fails, the button stays available as **Reinitialize**, which releases every group and tries them all again. |
| **Start** | Starts streaming from every device at once, and recording if **Record** is selected. If any device fails to start, none is left running. |
| **Run Routine…** | Starts one of the `.bvi`'s [routines](bvi-files.md#routines). Shown only when the file has routines. A routine always records. |
| **Record** | Record while streaming. Needs a file name and a folder. Locked while streaming. |
| **Balance All** | Runs DPIC cancellation on every group that has DPIC loops. Shown only when one does. |
| **Stop** | Stops streaming, ends the recording, and ends a running routine. |
| **Configure** | Opens the loaded `.bvi` for editing. **Apply** sends supported changes to the current session; **Apply & Save** also writes the file. |
| **Log** | The session log. The button shows how many warnings and errors arrived since you last looked. |
| **Mark Event** | Writes a timestamped event, with the optional text beside it, into the recording. Enter in the text box does the same. Needs an active recording. |

## The Experiment section

| Control | What it does |
| --- | --- |
| **File Name**, **Save Path** | Where the next recording goes. **Browse** picks a folder. The folder is on the computer running the server. |
| **Display Time (s)** | Seconds of data each plot shows, 1 to 30. |
| **Plot Layout** | Rows × columns of the plot grid, up to 4 × 3. Shrinking it removes the plots that no longer fit. |
| **Plot Sources** | Select a source to plot it in the next free cell; deselect to remove it. Sources are listed alphabetically as `Group: Source`. |

## Device sections

Expand a group in the settings sidebar to see its controls. A USRP group exposes settings such as transmit gain and carrier frequency. A microphone group exposes input gain. The server logs parameter changes during recording, and the Viewer lists them as **system events**. Changes that require reopening a device can interrupt its stream.

USRP sections split their settings into three tabs:

* **Radio**: gains, IF amplitude, phase and frequency, sample rate
  and carrier frequency;
* **Channels & DPIC**: the **channel map** and **DPIC loops**, which can only be
  changed while stopped, and **Balance**, which runs DPIC cancellation for this
  group. The interface remains responsive during balancing, and **Cancel** ends the search while streaming continues;
* **Display & Calibration**: a **display filter** that smooths what you see
  without modifying the recorded samples, and the **calibration** settings, which
  switch calibration pulses on and off and set their shape and timing.

## Status bar

* **Server**: "BioView Server Connected" when connected. **More…** opens a panel to
  scan the network for servers, type a server's address, connect and disconnect.
* **Device indicators** show whether each group has connected, started streaming or reported a failure. The group's settings section also shows its state in words.
* **Statistics** opens per-channel calibration signal-to-noise and the strongest
  harmonics of each plotted source.
* **Routine progress** shows the running routine's name and time left.
* **Activity** says what is happening ("Initializing…", "Streaming started",
  "RF failed: …"). Messages about something slow change to say so if it takes
  longer than usual.

## Routines

Choose a routine from **Run Routine…** after Initialize. The Monitor starts
recording to `<file name>_<routine>.bvr`, shows or plays the routine's
instruction, displays the remaining time in the status bar, and stops at the
specified end. The routine sets a duration and a saved-sample budget for each device.
Missing samples can still leave gaps or an early end. **Stop** ends a routine
early.

## When something goes wrong

* A device that fails to initialize turns red, and a dialog lists every group that
  failed with the reason, in the same words the log uses.
* Problems that affect the whole server (a driver that will not load, for
  example) are shown once when the Monitor connects, for device types your `.bvi`
  uses.
* If the server stops unexpectedly, the Monitor reports the loss and offers to
  start a replacement. The replacement has no initialized devices, so repeat
  **Initialize** before resuming acquisition.

See [Troubleshooting](../home/troubleshooting.md) for specific messages.
