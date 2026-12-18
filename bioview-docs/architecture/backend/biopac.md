# BIOPAC backend

`BIOPACBackend` streams packed analog scans using BIOPAC Hardware API (BHAPI) and assigns source names and timestamps before forwarding chunks. See [BIOPAC setup](../../introduction/devices/biopac.md) for driver installation and wiring.

## Sources

BHAPI allows enabling and disabling channels using flags. For example, a channel mask of `[1, 0, 1, 0]` gives you two samples per scan corresponding to channels 1 and 3. These are packed together, so you get the values for inputs 1 and 3 in that order. Thus, the BIOPAC Backend for BioView gives the resulting sources names of the form `<group>: <label>`.

Every acquired sample reaches the display, so the **display rate is the sample rate**; `display_downsample_factor` only sets the acquisition chunk size, capped at 100 ms of data so a low factor at a high sample rate cannot make the plot lag by a second.

## Timing

With the daemon running, the MP unit's own clock paces the samples, so sample *n* is stamped *offset + n / fs* on the host's clock. A read can reach the host late but never early, so the offset is the smallest *arrival − samples read / fs* seen so far; a read that stalls behind a busy host therefore moves no stamps. The offset may rise by at most 100 µs per second, which follows a unit whose crystal runs slower than the host's. When polling, each chunk is stamped with the host's clock when it arrives, less the chunk's own length. The timestamp does not account for fixed delay within the unit or DLL. The timestamp calculation subtracts the configured `latency_s`. See [measuring the delay](../../introduction/devices/biopac.md#timing).

## Acquisition: daemon versus polling

**`receiveMPData` — the buffered stream read (preferred).** A daemon thread inside the DLL continuously downloads and caches samples from the MP unit; `receiveMPData` blocks until the requested number of points exists and returns them *in order*. The emitted timeline matches the hardware clock exactly and one DLL call covers a whole chunk. `startMPAcqDaemon` must be called **before** `startAcquisition`, and the two transfer styles must not be mixed within one acquisition.

**`getMostRecentSample` — per-sample polling (fallback).** Used only when the DLL does not export `receiveMPData` or the daemon will not start. It returns the device's current value, without pacing the caller or guaranteeing a new sample on each call. The Python loop must therefore sustain the requested sampling rate despite the overhead of one driver call per sample, which can be limiting at 1 kHz.

Both paths read doubles from `mpdev` and convert each chunk to float32 as it is built, so display frames and recorded rows are float32. *This is usually fine since in practice we rarely get an SNR that beats the SQNR here.*

A polling rate below the configured value does not necessarily produce explicit gaps. Instead, samples are displayed against the nominal rate, which can make the trace advance more slowly than real time. BioView measures the achieved polling rate and reports excessive deviation from the requested rate.

## BHAPI reference

| Function | Description |
| --- | --- |
| `connectMPDev` | Establish device connection (USB or UDP). |
| `setAcqChannels` | Activate specific analog input channels. |
| `setSampleRate` | Define the sampling interval. |
| `startMPAcqDaemon` | Start the buffering daemon behind `receiveMPData`. |
| `startAcquisition` | Begin live data collection. |
| `receiveMPData` | Buffered, in-order block read. |
| `getMostRecentSample` | Latest sample with timestamp (polling fallback). |
| `stopAcquisition`, `disconnectMPDev` | Cleanup. |

```c
int connectMPDev(int deviceCode, int connectionType, const char* portName);
```

The backend maps each model to an `MPTYPE` and chooses a default `MPCOMTYPE` when `connection_type` is omitted. Validation rejects unknown models and unsupported connection types. USB discovery cannot enumerate Ethernet instruments, so those are resolved at connection time.

| Model | `MPTYPE` | Default `MPCOMTYPE` |
| --- | --- | --- |
| MP36 / MP36R | `103` | `10` (USB) |
| MP150 | `101` | `11` (Ethernet) |
| MP160 | `101` | `11` (Ethernet) |

BHAPI signals failure by returning a non-zero result code. BioView wraps every call and renders the code with its meaning — for example `MPDRVERR (code 2): the MP device driver did not respond` — so a failure explains itself instead of surfacing a bare number. *You're welcome.*
