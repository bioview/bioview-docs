# Acquisition client

The Monitor and Configurator use `bioview.client.handler.Client` to discover servers and manage a session. Commands travel over the control connection. A separate receiver, `DataStreamer`, reads the display stream, so waiting for samples does not block the interface.

## Discovery and control

The client probes local network addresses using a bounded thread pool. Once connected, it can request discovery, initialize device groups and send parameter updates. A Monitor also supplies the save target and routine label when it starts acquisition.

### Detecting a lost connection

A watchdog checks the control socket every few seconds. If the server disappears,
it clears connection state and notifies the window without waiting for the next
command to fail.

The client keeps the address it actually used to reach the server. The address
advertised in discovery may belong to another network interface and be
unreachable from a client using a VPN or a different subnet.

### Command tracing

Debug tracing records each control request, its response and the elapsed time:

```
-> START_STREAMING (Experiment={4 key(s): ...}, USRP={29 key(s): ...})
<- START_STREAMING: SUCCESS -- Data streaming started successfully in 812 ms
```

`GET_DEVICE_STATUS` exchanges are excluded because repeated polling would
obscure other control messages. The polling loop reports operation progress
separately.

## Monitor

`bioview.monitor.BioViewMonitor` is the acquisition window: the plot
grid, the settings panel, the log, the status bar and the routine controls.

* Data arrives as `(data, sources)` over a **queued** connection, so bursts are
  marshalled to the UI thread one event at a time and never re-enter the
  receiving path.
* Plot-source updates preserve existing selections. If the advertised source
  list changes, for example when a BIOPAC channel is enabled, removed sources
  release their grid cells while retained sources remain selected.
* Sources are named `Device: Source` (for example `BIOPAC: Ch1`,
  `USRP: Tx1Rx1`) everywhere they appear. Channel labels are only unique within
  a device, so a bare label is ambiguous as soon as two devices stream at once.
  The plot title carries exactly the name the selector shows.

### Routine instructions

`ui.routine_control.InstructionController` owns one active instruction. Starting
it again stops the previous instruction; stopping it repeatedly is safe. A media
player owns its audio output, and teardown blocks player signals before stopping
playback and scheduling deletion. Text timers and instruction windows are released
when the instruction stops, including after a failed start.

Missing or unreadable instruction files are reported through the controller's log
signal. Playback errors are reported through Qt's media error signal. Unexpected
setup and teardown exceptions propagate after cleanup; they are not converted
into missing audio devices or silently ignored. Qt Multimedia is a required
application dependency. Output selection uses an enumerated device snapshot so
matching and fallback rules can be tested without replacing Qt modules.

## Configurator

`bioview.configurator` enumerates devices attached to the server and provides an
interface for editing the properties exposed by each backend.

## Recording

The server writes the recording (see [the streaming path](streaming.md)). The
client sends the file name, folder and any routine label with
`START_STREAMING`, and the response identifies the recording path and any conditions that affect
recording, such as a missing server-side folder or incomplete device metadata. The format is documented in
[the .bvr format](../reference/bvr-format.md).

The data connection and receiver remain active throughout the session. Stopping a
stream only pauses the server's backends.
