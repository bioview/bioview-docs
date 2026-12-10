# Monitor controls

The Monitor loads the device groups in the study configuration. The command bar controls acquisition, the sidebar holds settings for each group and the plot grid displays selected sources. For operating steps, see [the Monitor guide](../guide/monitor.md).

## Layout

The settings sidebar and plots share a horizontal splitter. Expand a group to see its settings or drag the divider to give the plots more room. The status bar reports the server connection and group states. **F11** enters full screen and **Esc** returns to the maximized window.

## Command bar

| Control | Behaviour |
| --- | --- |
| **Initialize** | Bring up the device groups in the loaded configuration. Disabled until a server is connected. While any group failed to come up it stays enabled and reads **Reinitialize**, which releases every group and brings them all up again; once every group is up it is disabled and reads **Initialize** again. |
| **Start** | Begin free-running acquisition. |
| **routine** | Pick a declared routine. Starting one requires connected devices, no active stream, and a valid save target — routines always save. |
| **Record** | Record while streaming. Requires both a file name and a save folder; enabling it without them warns and reverts. |
| **Balance All** | Run the DPIC search on every group that has DPIC pairs, side by side. Shown only when one does. |
| **Stop** | Stop the stream, and tear down any running routine with it. |
| **Configure** | Open the configuration editor, to change the loaded configuration or save it as a `.bvi`. |
| **Log** | Open the log window. The button counts the warnings and errors logged since it was last opened. |

Grid layout and the save target are locked while streaming.

## Plot sources

The **Plot Sources** selector in the Experiment section lists every source the
server advertises, named `Device: Source` — `BIOPAC: Ch1`, `USRP: Tx1Rx1`.
Channel labels are only unique within a device, so the device prefix is what
keeps two devices' channels apart. The plot title carries exactly the same name.
Sources are listed, and plots laid out, in alphabetical order of that name, with
numbers compared as numbers (`Ch2` before `Ch10`); the Viewer uses the same order.

The grid is sized at startup to hold every `display_sources` entry, so a
configuration asking for five plots opens at 2x3 rather than the default 2x2.
Selecting a source assigns it the lowest free grid cell; deselecting releases the
cell. When the server's source list changes — enabling a BIOPAC channel, say —
the selector is reconciled rather than rebuilt blindly: sources that have gone
away are unplotted and their cells released, and surviving sources keep their
selections. Reducing the grid dimensions removes and deselects sources that no
longer fit.

**Display Time** sets the visible window in seconds. Plot buffers are sized from
each source's advertised display rate, so a 1 kHz BIOPAC channel and a decimated
RF channel both fill the same window correctly.

## Status bar

* **Server picker** — discovered servers, and connect/disconnect. A local server
  is found and connected automatically; the picker is for reaching a remote one.
* **Device indicators** show the state of each configured group and blink while a connection is in progress. The sidebar also displays the state in text.
* **Statistics** — opens `StatisticsDialog`: per-channel calibration SNR and the
  strongest harmonics above DC, each switchable with the experiment's `features`.
* **Routine progress** — the running routine's label and countdown.
* **Activity** — what the session is doing right now.

Use **More…** to choose a server or **Statistics** to inspect channel measurements.

### Activity messages

State changes are announced in the bar as well as in the log, which is closed by
default:

| Message | When |
| --- | --- |
| `Searching the network for BioView servers…` | Scan pressed |
| `Found n BioView server(s)` / `No BioView servers found` | That scan finished |
| `Connecting to <server>…` | A connection attempt started |
| `Connected to <server>` | The handshake succeeded |
| `Disconnected from server` | The connection ended |
| `The server stopped responding` | The server went away by itself |
| `Initialization started…` | Initialize pressed; stays up until it finishes |
| `Connecting <group>…` / `<group> connected` | Each group, as the server reaches it |
| `<group> failed: <reason>` | That group did not come up |
| `Initialized successfully!` | Every device group came up |
| `Initialized with errors (n/m device groups ready)` | Some came up, some did not |
| `Initialization failed` | No device group came up |
| `Discovering devices…` | Discover pressed |
| `Balancing <group>: <sweep> n/m` | A DPIC balance is running |
| `Balanced <group>` / `Balance failed on <group>` | That balance finished |
| `Streaming started` / `Streaming stopped` | The stream changed state |

Background rescans are silent. While the Monitor is disconnected it re-scans
every few seconds by itself; announcing each would put "No BioView servers
found" on screen on a loop. Only a scan the user pressed for is reported.

Activity levels use distinct colors: blue for operations in progress, green
for successful completion, red for failures, orange for warnings and muted
yellow for streaming transitions. This keeps normal acquisition activity
visually distinct from a completed operation.

Messages for active operations remain visible until replaced. Completion
messages clear after four seconds.

### Still working

A fixed status message cannot distinguish an operation that is progressing
normally from one that has exceeded its expected duration. `show_activity` takes an optional
`slow_message` / `slow_after_ms`, and replaces the first wording with the
second if the operation is still running by then ("Still connecting to lab-pc —
check that the server is running and reachable"). The escalation is cancelled by
the next message of any kind, so the second wording can only appear while the
first is still true.

Each operation carries its own threshold, because a handshake is slow at six
seconds and a USRP initialization is not slow at thirty:

| Operation | Escalates after |
| --- | --- |
| Connecting to a server | 6 s |
| Scanning the network | 8 s |
| Discovering devices | 15 s |
| Initializing devices | 30 s |
| DPIC balance | 20 s |

A **partial** initialization raises a dialog listing each failed group and its
reported cause, using the same descriptions as the log and Configurator. This
makes incomplete initialization explicit before signal inspection. Discovery
alone does not raise this dialog, since absence from a scan does not establish
an initialization failure. A command that fails before any group changes state
uses the same dialog to present the server's error information.

### Server-level faults

A backend that would not load, or a UHD that does not match its bindings, is a
fault of the *server*, not of any one device group. The server reports which
backends loaded with its identity, so both windows learn about it the moment
they connect, and both raise the same modal — wording from
`known_issues.json`, raw error behind **Show Details**, each distinct fault
shown once per window.

Fault reporting is scoped to each application's role. The Configurator reports
all unavailable backends because it supports hardware setup. The Monitor reports
only backends referenced by the loaded study, avoiding unrelated driver notices
during acquisition.

## Mark Event

Writes a timestamped user event into the active recording's metadata trailer.
It needs a save target and an active recording; annotations attach to a
recording, and there are no sidecar files. The description is optional: a blank
event is named `Event 1`, `Event 2`, … in the order marked within the recording.

## Settings sidebar

The sidebar stacks one collapsible section per configuration block in a vertically scrolling column. The experiment section controls the plots and recording destination. Device sections expose the parameters their backends accept during acquisition.

A channel map determines the rows emitted by a USRP group, so you can edit it only while stopped. The group can change the calibration overlay while streaming.

**Balance** starts the DPIC search and returns immediately; the button reads
*Balancing…* until the server reports the run has finished, and the rest of the
UI — including Stop — stays usable throughout. Stopping the stream aborts a
running balance rather than waiting out its time budget. The inject Tx is
retuned to the measure Tx's IF for the run, and the IF box updates to match:
the receive chain band-passes around the measure Tx, so a cancellation tone
anywhere else cannot reach it.

## Log

Debug logging records control requests, responses and elapsed times. Repeated
device-status polling is excluded to keep other control messages visible.

Errors that BioView recognises are rendered through the shared issue catalogue,
so a cause such as a driver blocked by Memory Integrity reads the same here as
it does in the Configurator.
