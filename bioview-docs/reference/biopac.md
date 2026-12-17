# BIOPAC backend

BioView gets BIOPAC samples through the vendor's Windows Hardware API. If the device is plugged in and the server still can't load `mpdev.dll`, point `mpdev_path` at the DLL on the acquisition computer. Once the driver is available, `BIOPACBackend` can read the analog channels you've turned on. [BIOPAC setup](../guide/devices/biopac.md)

## Sources

A channel mask of `[1, 0, 1, 0]` gives you two samples per scan. mpdev packs the enabled inputs together, so you get the values for inputs 1 and 3 in that order. BioView gives the resulting sources names of the form `<group>: <label>`.

Every acquired sample reaches the display, so the **display rate is the sample
rate**; `display_downsample_factor` only sets the acquisition chunk size, capped at
100 ms of data so a low factor at a high sample rate cannot make the plot lag by a
second.

One server runs one BIOPAC group. mpdev drives one unit per process, and two groups
sharing it have not been tested, so a second BIOPAC group is refused when it
connects, naming the one already connected.

## Timing

With the daemon running, the MP unit's own clock paces the samples, so sample
*n* is stamped *offset + n / fs* on the host's clock. A read can reach the host
late but never early, so the offset is the smallest *arrival − samples read / fs*
seen so far; a read that stalls behind a busy host therefore moves no stamps. The
offset may rise by at most 100 µs per second, which follows a unit whose crystal
runs slower than the host's. When polling, each chunk is stamped with the host's
clock when it arrives, less the chunk's own length. Either way, whatever the unit
and the acquisition daemon add before a chunk arrives is not seen. To measure it,
record a train of pulses that reaches a BIOPAC input and another device at the
same instant, then:

```
poetry run python tools/edge_lag.py session.bvr "RF: Tx1Rx1" "BIOPAC: Ch1"
```

A steady lag is latency; set it as `latency_s` and every later stamp is moved
earlier by that much.

## Acquisition: daemon versus polling

If the trace keeps scrolling slowly at the rate you asked for, check whether BHAPI is buffering a block of samples or making the server ask for each sample individually. One call per block is much easier to keep up with.

**`receiveMPData` — the buffered stream read (preferred).** A daemon thread
inside the DLL continuously downloads and caches samples from the MP unit;
`receiveMPData` blocks until the requested number of points exists and returns
them *in order*. The emitted timeline matches the hardware clock exactly and one
DLL call covers a whole chunk. `startMPAcqDaemon` must be called **before**
`startAcquisition`, and the two transfer styles must not be mixed within one
acquisition.

**`getMostRecentSample` — per-sample polling (fallback).** Used only when the
DLL does not export `receiveMPData` or the daemon will not start. It returns
the device's current value, without pacing the caller or guaranteeing a new
sample on each call. The Python loop must therefore sustain the requested
sampling rate despite the overhead of one driver call per sample, which can be
limiting at 1 kHz.

Both paths read doubles from `mpdev` and convert each chunk to float32 as it is
built, so display frames and recorded rows are float32. Float32 keeps about seven
significant digits, at least the resolution of the units' 16- and 24-bit converters.

A polling rate below the configured value does not necessarily produce explicit
gaps. Instead, samples are displayed against the nominal rate, which can make
the trace advance more slowly than real time. BioView measures the achieved
polling rate and reports excessive deviation from the requested rate.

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

Each model is described once, with the connections it supports:

| Model | Device code | Connections | Confirmed on a unit |
| --- | --- | --- | --- |
| MP36 / MP36R | `103` | USB (`10`) | yes |
| MP150 | `101` | Ethernet (`11`) | no |
| MP160 | `101` | Ethernet (`11`) | no |

`connection_type` defaults to the model's first connection, and one the model
does not support is refused when the group connects, naming what it does
support; so is a model BioView does not know. The settings panel offers only
the model's connections. A unit on Ethernet cannot be listed by USB discovery,
so its group is left for connecting to find, with `port` on `"auto"`.

The MP150 and MP160 codes have not been seen to work on a unit. Connecting one
logs a warning, and if it does not connect, `device_code` and `connection_type`
can be set directly from the `MPTYPE` and `MPCOMTYPE` values in BIOPAC's
`mpdev.h`. `port` is `"auto"`, a COM port such as `"COM3"`, or a UDP address such
as `"169.254.111.111"`.

BHAPI signals failure by returning a non-zero result code. BioView wraps every
call and renders the code with its meaning — for example
`MPDRVERR (code 2): the MP device driver did not respond` — so a failure
explains itself instead of surfacing a bare number.

Make sure the DLL's architecture matches the Python interpreter (32- vs 64-bit),
and that firewall and driver permissions allow device access.
