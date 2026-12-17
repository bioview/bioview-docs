# Acquisition client

You use the same window to send commands and watch the plots, but those jobs use two connections. The Monitor and Configurator use `bioview.client.handler.Client` for discovery and control. `DataStreamer` waits for display frames on a separate connection, so waiting for the next chunk doesn't hold up the interface.

--8<-- "includes/diagrams/acquisition-client.html"

## Discovery and control

The client probes local network addresses using a bounded thread pool. Once connected, it can request discovery, initialize device groups and send parameter updates. A Monitor also supplies the save target and routine label when it starts acquisition.

### Detecting a lost connection

A watchdog checks the control socket every few seconds. If the server disappears,
it clears connection state and notifies the window without waiting for the next
command to fail.

If you reach the server by VPN, the address it advertises might be for a lab network you can't reach. The client keeps the address that worked.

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

`bioview.monitor.BioViewMonitor` receives `(data, sources)` through a queued
Qt signal. The UI thread handles each update in its event loop, independently
of the socket receiver. See [Monitor](../apps/monitor.md#plot-sources) for
source labels, selection and plot layout.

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
