# BioView Monitor

![](../../assets/monitor-showcase.svg)

This is the main interface for controlling and running an experiment. While data can be recorded in a headless manner using only a server, in most cases having the Monitor open is desirable in order to check the signal being acquired and make adjustments to the setup before you actually start recording as well as to monitor the signal during recording. It is also useful for annotating events as they happen during the experiment.

## Launching

You may launch a monitor instance by either opening the app directly *(at which point it will ask you for a `.bvi` file)* or you can launch it with a specified configuration by double-clicking on a `.bvi` file. As part of launch, a backend [server](../../architecture/server.md) will automatically be spawned and connected to. However, you can always select another server (such as another computer on local network) by clicking on the status bar.

## Layout

There are 4 broad regions in the interface -

1. **Command Bar:** At the very top is the command bar which controls the overall flow of the experiment. Here, you will have options to initialize devices, start/stop recordings, annotate events, and run timed routines.  
2. **Sidebar:** This is a pane located on the left side of the UI, containing device-specific controls as well as app controls (such as plot layout).
3. **Plotting Area:** The bulk of the monitor is full of plots, the layout of which can be controlled using the sidebar. You can right-click on plots to get more control over data displayed.
4. **Status Bar:** At the very bottom is the status bar containing important messages about the system and services running. For example, it will inform you about server connection status and device availability. You may also click on it to change the server connected to.

## Command bar

| Control | What it does |
| --- | --- |
| **Initialize** | Connects to every group in the study once a server is connected. If any group fails, **Reinitialize** releases the groups and retries them all. |
| **Start** | Starts streaming from all initialized groups and records if **Record** is selected. If a group fails to start, the server stops the groups that started. |
| **Run Routine…** | Shown when the study defines a routine. A routine requires initialized devices and a valid save target, and always records. |
| **Record** | Saves the stream to the file name and folder in the Experiment section. The checkbox is locked during acquisition. |
| **Balance All** | Runs DPIC cancellation on groups with configured DPIC loops. |
| **Stop** | Stops streaming, ends the recording and ends a running routine. |
| **Configure** | Opens the loaded `.bvi` for editing. **Apply** sends supported changes to the current session. **Apply & Save** also writes the file. |
| **Log** | Opens the [session log](#log). The button counts warnings and errors since you last opened it. |
| **Mark Event** | Adds a timestamped [annotation](#marking-an-event) to the active recording. |

### Marking an event

During a recording, you can enter a description (optional) and select **Mark Event** or press **Enter** in the description field to annotate this point of time. If no description is provided, they are numbered and stored as `Event 1`, `Event 2` and so on. These are stored as part of the recording file and can be viewed under [events in the Viewer](viewer.md#events).

### Routines

A routine is basically a fixed time experimental run with similar instructions provided. You can specify these in your BVI files, and they will show up in a drop-down in the command bar. From then on, you can just select a routine from the drop down to run it (of course, after initializing). When run as a routine, files are recorded as `<file name>_<routine>.bvr`, simultaneous instructions are played in the background, and a countdown is shown in the status bar allowing the user to see time elapsed in the routine. See [timed routines](../../guarantees/integrity.md#timed-routines) for more information.

### Log

Click on **Log** to see the session history. You can choose the granularity with which you want to see logging and it provides you with more information should you need it for validation. This is useful mainly when things seem to have gone wrong or appear to be stuck. Typically, BioView tries to handle errors and alerts for them using a properly formatted message in the GUI but whenever this is not the case, the log may be your best friend.

## Sidebar

### Experiment Control

| Control | What it does |
| --- | --- |
| **File Name**, **Save Path** | Where the next recording goes. The folder is on the computer running the server. Use **Browse** to pick a folder and set the save target before starting the stream. |
| **Display Time (s)** | Seconds of data each plot shows, from 1 to 30. |
| **Plot Layout** | Rows × columns of the plot grid, up to 4 × 3. Change the layout while stopped. |
| **Plot Sources** | Select channels to show in the plot grid. |

#### Plot sources

The selector and plot titles use the same `Group: Source` label, such as `BIOPAC: Ch1` or `USRP: Tx1Rx1`. Labels sort by name with numeric parts in numeric order, so `Ch2` appears before `Ch10`.

On startup, the grid expands as needed to fit the study's `display_sources`. Selecting a source fills the next free cell. Deselecting a source frees that cell. When a device's channel list changes, the Monitor removes unavailable channels and keeps the surviving selections. Shrinking the grid deselects the channels that no longer fit.

### Device sections

Expand a group in the sidebar to see its hardware controls. Supported settings, such as microphone gain, can be adjusted during acquisition. The server records parameter changes as [system events](viewer.md#events). Changes that require reopening a device can interrupt its stream.

For example, USRP blocks have three sub-tabs -

* **Radio** sets gains, IF amplitude, phase and frequency, sample rate and carrier frequency.
* **Channels & DPIC** selects the [channel map](../../architecture/backend/usrp.md#channel-addressing-and-mimo) and cancellation loops while stopped. **Balance** runs [DPIC](../../architecture/backend/usrp.md#configuration-and-controls) while the Monitor remains responsive. **Cancel** ends the search while acquisition continues. **Stop** ends both.
* **Display & Calibration** contains the filter for the live plot and controls for calibration pulses. The display filter leaves the recorded samples untouched.

*This is of course just an example. Other devices will work differently depending on their implementations.*

## Status bar

* **Server** shows the connection state. Select **More…** to scan for servers, enter an address, connect or disconnect.
* **Device indicators** show each group's state, blink while it is connecting and turn red on failure. The sidebar shows the state in words.
* **Statistics** shows calibration signal-to-noise ratio and the strongest harmonics for plotted sources, as enabled by the experiment's `features`.
* **Routine progress** shows the running routine's name and time left.
* **Activity** reports operations such as initialization, balancing and streaming, with the failed group's reason when available. Background network scans are silent. Completion messages clear after four seconds.

If an operation takes longer than expected, the activity message changes while the operation is still running. The thresholds are 6 seconds for connecting, 8 for a network scan, 15 for device discovery, 30 for initialization and 20 for a balance.
