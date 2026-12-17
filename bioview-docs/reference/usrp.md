# USRP backend

If you put two Ettus radios in a group, the Monitor can show their transmit and receive pairs together. `USRPBackend` uses UHD's Python bindings to configure B2xx, N2xx, X3xx and N3xx radios and decides how their physical ports map to rows in a recording. If you're still wiring up the radio, start with the device guide. [USRP setup](../guide/devices/usrp.md)

## Prerequisites

* UHD with Python bindings (`import uhd` must work in the server's interpreter).
* FPGA images for the device. The frozen bundle ships the B2xx images and points
  `UHD_IMAGES_DIR` at itself; a B2xx loads them at every power-up. N2xx and X3xx
  radios keep theirs in flash, and N3xx radios run their own Linux, so those
  must already match the bundled UHD (see [FPGA images](#fpga-images)).
* For a networked radio, a host set up for it (see
  [Networked radios](#networked-radios)).

If `import uhd` fails, the USRP backend is recorded in `UNAVAILABLE_BACKENDS`
with the reason and reported to the Configurator — it does not silently vanish
from the device list.

BioView requires NumPy 2 and is built and tested against UHD 4.11; use that
version's Python bindings.

## Device names

You can give a radio a name that makes sense in your study, such as `ChestRadar`. BioView looks it up by serial number on the acquisition computer. The alias is stored there, and UHD can still see the name in the radio's EEPROM.

Two caches back this:

| Cache | Maps | Used for |
| --- | --- | --- |
| `usrp_serial_numbers` | name → serial | Turning the name in a configuration file into something `uhd.find` can address. |
| `usrp_device_aliases` | serial → assigned name | Overlaid during discovery. |

Because the alias is applied *at discovery*, configuration files, the channel
map and the serial cache all just see the chosen name; nothing downstream knows
an alias is involved.

N2xx and X3xx radios often have no name stored on them. Discovery names such a
radio from its product and serial (an N210 with serial `F5A1` becomes
`N210r4_F5A1`) and both the Monitor and the Configurator say so in a dialog, so
the name can be used in configurations or replaced with a chosen one.

Renaming is the one editable property the Configurator exposes today. Note that
a renamed radio keeps announcing its old name over the wire until it is power
cycled — BioView's alias is already in effect, but the device itself has not
caught up.

`uhd.find` results are cached for a minute, and the alias is overlaid while
building that cache, so a rename drops the cache; otherwise the very next
listing would still report the old name.

## Concurrency

`uhd.find()` is **not safe to call concurrently**. The server calls it from
per-client command threads as well as from the device-init path, and two
overlapping calls have taken the process down with a Windows access violation.
It is serialized behind a lock, which also makes the discovery cache's
read/refresh atomic so a second caller waits for the first result instead of
re-running discovery against a half-cleared cache.

## Networked radios

N2xx, X3xx and N3xx radios are found by UHD's UDP broadcast on each of the host's
networks, so the host needs an address on the radio's subnet; the User Guide's
[networked radios](../guide/devices/usrp.md#networked-radios) lists the factory
addresses and host settings. UHD sizes frames to the path MTU when a radio opens,
so jumbo frames need no BioView setting. When discovery finds no radio at all, the
device status repeats those points.

## FPGA images

UHD refuses to open a radio whose FPGA or firmware images were built for a
different UHD. BioView recognises that refusal and says how to fix it: for an
N2xx or X3xx, download the images with `uhd_images_downloader -t usrp2` or
`-t x3xx`, then load them with `uhd_image_loader --args=type=...,addr=...`
(the message fills in the radio's own type and address) and power-cycle it. An
N3xx is updated as a whole, following Ettus' manual for it. Both need UHD's
command-line tools, from an Ettus installation of the same UHD version.

## Configuration

Keys and defaults are in the [configuration reference](configuration.md#usrp-block).
Group-level keys (`sample_rate`, `carrier_freq`, `signal_scheme`) apply to every
radio; per-channel lists are in each radio's local channel order.

## Channel addressing and MIMO

Two radios can both have a local Tx 0. To tell them apart in `channel_map`, number the transmitters across the whole group starting at 0, and do the same for the receivers. Use the order in `hardware`, then each radio's `tx_channels` and `rx_channels` order. These are the indices to use for pairs and cancellation loops.

```json
"hardware": {
  "MyB210_4": { "tx_channels": [0, 1], "rx_channels": [0, 1] },
  "MyB210_7": { "tx_channels": [0],    "rx_channels": [0, 1] }
}
```

In this group, the first radio supplies global Tx 0 and 1 and Rx 0 and 1. The second supplies Tx 2 and Rx 2 and 3.

--8<-- "includes/diagrams/channel-map.html"

### Layouts

| Layout | Measurement pairs |
| --- | --- |
| `full_nxn` (default) | Form every pair of measurement Tx and Rx channels. |
| `hybrid_mimo` | Form pairs from the channels named in `mimo.tx_global` and `mimo.rx_global`. |
| `custom` | Use the explicit pairs in `pairs`, with an optional label for each. |

In the first two layouts, the backend excludes DPIC injection transmitters and any receive channels that share their hardware channel. The default label `Tx<i>Rx<j>` uses one-based positions within the measurement set. Use global indices in the configuration and these labels to select sources for plotting.

This hybrid layout measures Tx 0 and 1 against Rx 0 and 1, with Tx 2 reserved to cancel the path from Tx 0 to Rx 0.

```json
"channel_map": {
  "layout": "hybrid_mimo",
  "mimo": { "tx_global": [0, 1], "rx_global": [0, 1] },
  "dpic": [{ "inject_tx": 2, "measure_tx": 0, "measure_rx": 0 }]
}
```

A custom layout can name individual pairs for the signals they measure.

```json
"channel_map": {
  "layout": "custom",
  "pairs": [
    { "tx": 0, "rx": 0, "label": "Chest" },
    { "tx": 1, "rx": 2, "label": "Wrist" }
  ]
}
```

## Families and defaults

Anything a radio's entry (or its group) leaves out is filled in from the radio's
family, which discovery reports:

| Family | Subdev | Channels | Default gain (dB) |
| --- | --- | --- | --- |
| B200, B200mini, B205mini | `A:A` | 1 | 30 |
| B210 | `A:A A:B` | 2 | 30 |
| N200, N210 | `A:0` | 1 | 15 |
| X300, X310 | `A:0 B:0` | 2 | 15 |
| N300 | `A:0 A:1` | 2 | 30 |
| N310 | `A:0 A:1 B:0 B:1` | 4 | 30 |
| N320, N321 | `A:0 B:0` | 2 | 30 |

The settings panel bounds each control by Ettus' specification for the radio
it belongs to: each channel's gains by its own radio, the sample rate and
carrier by what every radio in the group can reach.

| Family | Carrier | Rx gain (dB) | Tx gain (dB) | Max rate |
| --- | --- | --- | --- | --- |
| B2xx | 70 MHz – 6 GHz | 0 – 76 | 0 – 89.75 | 61.44 MS/s |
| N2xx (UBX) | 10 MHz – 6 GHz | 0 – 31.5 | 0 – 31.5 | 25 MS/s |
| X3xx (UBX) | 10 MHz – 6 GHz | 0 – 31.5 | 0 – 31.5 | 200 MS/s |
| N300, N310 | 10 MHz – 6 GHz | 0 – 75 | 0 – 65 | 153.6 MS/s |
| N320, N321 | 3 MHz – 6 GHz | 0 – 60 | 0 – 60 | 250 MS/s |

The N2xx and X3xx figures are a UBX daughterboard's; other boards span less,
and UHD clamps a request to what the board can do. After every tune BioView
reads back where each channel landed, and a channel more than 1 Hz from the
carrier asked for is reported.

A radio whose product is not in the table above (an E3xx or X4xx, say) is named
in a dialog when it is discovered. It opens with a B210's defaults, and if the
radio refuses that subdev spec, the error names the radio's own, to copy into
`rx_subdev` and `tx_subdev`.

### Transport arguments

A B2xx opens with `num_recv_frames=1024`, which keeps the USB receive path from
overflowing. Networked families open with UHD's defaults, which size frames to
the link. `device_args` adds to or overrides either, for one radio or the group:

```json
"device_args": "recv_frame_size=8000,send_frame_size=8000,num_recv_frames=256"
```

Every family receives on `RX2` and transmits on `TX/RX` unless `rx_antenna` or
`tx_antenna` (one name, or one per channel) says otherwise. The antenna is
checked against the list the radio reports, so a daughterboard without that
port (a TwinRX has no `TX/RX`) is refused when the radio opens, naming what it
does offer. Channels default to every channel the subdev spec gives, amplitudes
to 1, phases to 0, and IFs to 10 %, 15 %, 20 % … of the sample rate.

## Sample rate

If you request 3 MS/s on an N210, you get about 3.0303 MS/s. Rates on N2xx, X3xx and N3xx radios depend on available divisors of the master clock. At connection, BioView reads back the rate the device reached and uses it for demodulation, saving and plotting. The radios in a group have to agree on that rate to initialize. A B2xx can select a master clock to suit the requested rate.

## Clocks and timing

`clock` and `pps` each take `"internal"`, `"external"` or `"gpsdo"`. Each radio
is opened as its own device, so UHD's `"mimo"` source, which shares a reference
over a MIMO cable between two boards of one device, is refused. An external
reference that does not lock within a second fails the open.

At initialization, the backend sets each radio's time counter to zero. With a shared PPS reference, it schedules the reset for the next pulse edge. With internal timing, it issues a separate host command to each radio, so the counters can start at different times. A shared 10 MHz reference also controls relative frequency drift when a transmitter and receiver are on different radios. The Monitor identifies pairs that use independent clocks.

If one radio misses a block, its next good buffer still carries the radio's original timestamp. The group omits the interval that any radio missed so its rows stay aligned. You can see the loss as a gap in the sample index. The timestamp on that buffer also gives the recorder its wall-clock offset.

## Warnings at connect

Anything the group should know about but can run with (a sample rate the master
clock could not reach, a carrier outside the front end, sources across radios
without a shared reference) is logged on the server and shown in the Monitor's
"About your devices" dialog when the group connects.

## Runtime parameters

Gains, amplitudes, phases, the calibration overlay and the DPIC weights can all
be changed while streaming. They go through each transmit worker's command
queue rather than mutating the scheme object, which would race waveform
generation on another thread.

## Notes from the field

* B210s behave poorly with UHD's default number of receive frames, hence the
  family's `num_recv_frames=1024`.
* Keeping the receive buffer small produces spikes in the data from filtering
  edge effects.
* Opening the radio is the expensive step, not starting the stream: `uhd.find`
  alone takes seconds, and initialization is allowed 150 s. Start resumes
  threads that already exist and is measured at about 0.4 s for a two-channel
  device.
* `save_downsample_factor` sets the recorded rate; `display_downsample_factor` thins only the plots — see
  [the streaming path](../architecture/streaming.md). Saved and displayed rows are
  float32, the precision the demodulator computes in.
* Several groups initialize concurrently, so a second radio group adds little to
  Initialize; see [the server](../architecture/server.md#initialization-and-stop).


## Signal processing

The [CW, FMCW and pulsed Doppler schemes](signal-schemes.md) use the same receive pipeline, parameter updates and calibration overlay. The receive chain band-passes around each measurement transmitter's `if_freq` using its `if_filter_bw`. Set these in each radio's local Tx order. A [DPIC injection transmitter](dpic.md) uses the same IF as the transmitter it cancels.

### Amplitude and phase

If you want both amplitude and phase in the Monitor, set `"components": ["amplitude", "phase"]`. Each pair then supplies adjacent rows such as `Tx1Rx1` and `Tx1Rx1_Phase`. Use `display_sources` to choose which ones open plots. The default stream carries amplitude. Both values come from the same complex baseband average after the backend removes the static transmit phase.

The save stream can carry both components with one display row per pair. With `save_both_components` enabled, the default, the writer stores them as paired records in that case. When both components are streamed, each is saved as its own row. Use `save_both_components: false` to save only the streamed rows. With `save_iq: true`, the two slots carry I and Q, and the streamed `_Phase` label refers to Q. See [What is streamed and what is recorded](configuration.md#what-is-streamed-and-what-is-recorded).

### Calibration reference rows

The calibration overlay applies gated amplitude modulation and can be switched during streaming. While `calibration.record_reference` is enabled, the backend exposes a `CalRef_Tx<n>` row for each transmitter in `calibration.inject_channels`, even when the overlay is off. The default list is `[0]`, which adds `CalRef_Tx1`. The reference rows are both streamed and saved.
