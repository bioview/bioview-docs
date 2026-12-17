# Troubleshooting

If a device won't connect, a plot looks wrong or you can't find a recording, start with the message BioView gave you. Open **Bug Reporter** and select the run from around the time it happened. For device and recording errors, look at the **Server** log on the computer with the instruments. If the server never came up, try **Server console**. [Collect logs with BioView Bug Reporter](../contributing/reporting.md#collect-logs-with-bioview-bug-reporter)

## Networking issues

### The status bar says "BioView Server Disconnected"

The Monitor and Configurator normally start or reuse a local server. If the
status remains disconnected, check the log for a startup or connection error.
Another program may be using the control or data port (8998 and 8999 by default).

To use different ports, launch BioView with:

```bash
bioview --control-port 9998 --data-port 9999 study.bvi
```

If you disconnected deliberately, reconnect from the server selector. The app
does not automatically undo a manual disconnection.

### A server on another computer is not found

The scan checks local networks, up to a /24 on each. A server on another subnet
or behind a VPN may not appear. Use the keyboard button beside the scan button
and enter the server's address or hostname.

If you can enter the address and still get no reply, check these in order.

1. Make sure the server is running on the acquisition computer.
2. Check that its connection settings admit your computer.
3. Check that the firewall allows the selected control and data ports.

See [recording from another computer](../apps/remote.md).

### The recording is not in the folder I chose

**Save Path** refers to a folder on the computer running the server. If that
folder does not exist, the server falls back to its working folder. The
Monitor's log reports the fallback and names the recording when it starts.

## Driver issues

### BIOPAC device fails to initialize

Check the actual error first; initialization can fail for several reasons.

* **The DLL cannot be found:** install BIOPAC's Hardware API and set `mpdev_path`
  to the installed `mpdev.dll` if it is not on `PATH`.
* **The unit is busy:** close other programs using it, including AcqKnowledge or BSL.
* **The model or connection is wrong:** check `model`, `port`, and
  `connection_type` against your unit.
* **Windows reports a blocked driver:** check Device Manager and the Windows
  Security message. Memory Integrity can block an incompatible driver; confirm
  that this is the reported cause before changing the system configuration.
  On a managed computer, involve the administrator responsible for that policy.

The [BIOPAC guide](../guide/devices/biopac.md) covers setup and device codes.

### uhd was not found

The installers include UHD. When running from source, check that UHD 4.11's
Python bindings are installed in the same environment as BioView. See
[setting up BioView from source](../contributing/contribution-guidelines.md#setting-up).

### USRP device not found

1. Check the radio's power and USB or network connection. Then press **Discover
   Devices** in the Configurator on the computer running the server.
2. Use the name shown by that Configurator in your `.bvi`. BioView aliases are
   stored per computer, so a name assigned on another machine may not exist here.
3. For a networked radio, check the host's subnet and UDP connectivity. See
   [networked radios](../guide/devices/usrp.md#networked-radios).

### A USRP refuses to open over its FPGA or firmware

An N2xx or X3xx stores images in flash that must match the UHD version BioView
uses. Follow the device-specific commands named in the error. See
[FPGA images](../reference/usrp.md#fpga-images).

## Performance issues

### The plot scrolls too slowly

The time axis uses the advertised sample rate. If acquisition delivers fewer
samples than expected, the trace can appear to advance slowly.

For BIOPAC, check for a warning about the per-sample polling fallback. A Python
loop and driver call per sample may not keep up at the requested rate. Try a
lower sample rate or check the Hardware API setup. See
[BIOPAC timing and performance](../guide/devices/biopac.md#if-the-plot-scrolls-slowly).

### Data drops

Start with the queue named in the log. A dropped display chunk may only affect what you saw during the run. A dropped save chunk affects the recording itself.

| Where chunks are dropped | What to check | Effect |
| --- | --- | --- |
| Raw USRP receive queue | Processing load and acquisition settings | Samples can be lost before saving or display. |
| Save queue | Disk activity, the destination drive, and recorder load | Missing saved chunks appear as gaps in the recording. |
| Display or shared data queue | Network throughput and display load | Live plots lose chunks; a display-only drop does not remove saved samples. |

If the plots are falling behind, try fewer plots, a shorter display window or a lower USRP display rate. If the save queue keeps dropping data, check the sustained write speed of the destination and the rate you're trying to record. [Streaming and recording](../architecture/streaming.md)

### High CPU utilization

Try fewer plots or a shorter display duration to reduce GUI work. For a USRP,
increasing `display_downsample_factor` reduces the display stream without
changing the recorded rate.

Device processing and saving continue even when a source is not plotted.
If backend processing is the bottleneck, review the acquisition settings and
number of measurement channels rather than only the plot layout.

## Data integrity issues

### Incorrect microphone recording

A loopback input such as **Stereo Mix** or **What U Hear** records the computer's
output, which may include participant instructions. Choose the intended input
by name in the `.bvi`, then preview the signal before recording. See
[choosing the input](../guide/devices/microphone.md#choosing-the-input).

### Spikes in the displayed data

For a USRP, check whether the spikes line up with receive-buffer boundaries or
with a loss warning. Small buffers can make filtering edge effects visible;
review `num_recv_frames` in `device_args` and the
[USRP backend notes](../reference/usrp.md). A spike alone does not establish the cause.

## Performance considerations

* Allow processing capacity for every acquired channel, not just the visible plots.
* Check sustained storage throughput when choosing a saved rate.
* Bounded queues limit backlog. They can drop data when a consumer falls behind;
  they do not guarantee a lossless recording.
* Start with the defaults, then change rates and decimation to suit the study.
