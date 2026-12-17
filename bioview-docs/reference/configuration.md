# Study configuration (.bvi)

Use this page when you know which setting you need and want to check its default, range or where it goes in a `.bvi`. If you're putting together your first study, start with a small working file and come back here as you add devices or routines. [Designing an Experiment](../guide/bvi-files.md) · [Example configurations](../guide/examples.md)

## Find a setting

* [Experiment](#experiment-block): recording location, plots, and timed routines.
* [USRP](#usrp-block): radio settings, channel maps, and saved/display rates.
* [BIOPAC and microphone](#biopac-and-microphone-blocks): instrument settings.
* [Every key](#every-key): the generated tables, including defaults and ranges.

An Experiment block applies to the entire run. A device block applies to one group, and a radio under `hardware` can override some of the group's settings.

## Source of truth

Two places in `bioview.datatypes.configuration` describe every key, and
`tests/core/test_config_schema.py` keeps them in step:

* each configuration class's `BASE_<TYPE>_CONFIG` (defaults) and `KNOWN_KEYS`
  (what the class reads), used when the Monitor or server parses a file;
* `schema.py`'s `BlockSchema` per type: every user-facing key with its kind,
  default and help text, used by the [BVI Editor](../apps/bvi-editor.md) and to
  generate the [tables below](#every-key).

A setting's default in the schema is taken from the `BASE_…` dict where one
exists, so the two cannot disagree. Keys whose default is decided elsewhere (by
the USRP family, by the DPIC balancer's dataclass, by the backend) carry that
value or `None` in the schema with the rule in their help text.

## Parsing

`parse_configuration_file` reads a JSON object and calls `datatypes.configuration.validation.problems` before constructing any configuration blocks. Each top-level name identifies a block. Its `type` selects the configuration class from the registry.

A mistake can be valid JSON and still make an invalid study. For example, two enabled BIOPAC inputs need two labels. If BioView can't read the file, can't parse it or finds a configuration problem, the parser raises `ValueError`. The Editor's **Checks** uses the same validation for unknown keys and block types, out-of-range values, duplicate Experiment blocks and inconsistent settings.

The Monitor supplies default experiment settings if the file omits the Experiment block. Multiple USRP groups can use different carriers and channel maps. The server admits at most one BIOPAC group.

The `.bvi` extension is conventional; `.json` is accepted everywhere. The Windows
installer registers `.bvi` with the Monitor (open) and the BVI Editor (edit); the
Flatpak declares `application/x-bvi` in its MIME package; `bioview <file>.bvi`
infers the Monitor role from the suffix.

## Experiment block

`display_sources` accepts a group-qualified source name (`BIOPAC: Ch1`) or a channel label (`Ch1`). Use the qualified form when groups share a label. The Monitor selects a matching source the first time it appears.

Use `plot_rows` and `plot_columns` to set the initial grid. For an omitted dimension, the Monitor uses the layout calculated from the requested sources. The grid has at most four rows and three columns. `display_time_s` sets the visible duration in seconds.

Set both `file_name` and `save_dir` before you turn on **Record**, or the Monitor will clear the checkbox again. Remember that `save_dir` is on the computer running the server. If that folder is missing, the server issues a warning and uses its working directory.

`save_label` and `record_duration_s` are read by the server but set by the Monitor
when a routine starts; they are not written manually.

### Routines

`ui.routine_control.routine` parses each entry when the configuration is opened:

* `duration`: a number of seconds, a unit-suffixed string (`"3m"`, `"90s"`,
  `"1h"`), or a clock string (`"mm:ss"`, `"hh:mm:ss"`), via `parse_duration`.
* `instruction.type`: `audio`, `video` or `text`. Audio needs no window; text and
  video open a popup.
* `instruction.file` resolves relative to the `.bvi`'s folder.
* `instruction.per_line_duration` takes the same forms as `duration`; with it the text popup
  shows one line at a time. Set `instruction.words_per_minute` to highlight successive words instead.

The configuration reader checks routine values before the Monitor builds its menu. At playback, the instruction controller reports a missing or unreadable file in the Monitor log.

### Choosing the speaker

`audio_output_device` (or one instruction's `output_device`) is matched against the
enumerated output names, exact first, then as a case-insensitive substring. `null`
or `"default"` takes Qt's default output. The available names are written to the
log at startup for any configuration with media instructions, and a name matching
none of them is logged as a warning rather than silently falling back.

## USRP block

### Group keys and radio keys

`hardware` maps radio names to per-radio dicts. The [USRP channel map](usrp.md#channel-addressing-and-mimo) uses global Tx and Rx indices across the group.

Radio keys (`RADIO_KEYS`: channels, subdevs, gains, amplitudes, phases, IFs,
antennas, `device_args`, `clock`, `pps`, `serial`) may be given per radio or once
for the group. `usrp_families.with_family_defaults` fills what neither gives from
the radio's family: subdev spec, antennas, every channel the subdev offers, gains,
amplitude 1, phase 0, IFs at 10 %, 15 %, 20 % … of the sample rate. A scalar in
place of a per-channel list is broadcast. A list of the wrong length is refused
at connect, naming the radio and the key.

`if_filter_bw` is read from each radio's entry when the channel registry is built
(default 5 kHz per Tx channel); a group-level value does not reach radios listed
under `hardware` until it is changed live. A group with no `hardware` is itself
one radio, named by `device_name` or else the group id.

UHD's `"mimo"` reference is refused: each radio opens as its own device, and that
source needs two boards in one. `cdma` is refused at connect because nothing
receives it yet.

### Example: group settings and per-radio overrides

```json
"RF": {
    "type": "USRP",
    "sample_rate": 1000000,
    "tx_gain": 10,
    "hardware": {
        "ChestRadar": {"tx_gain": 20},
        "WristRadar": {}
    }
}
```

In this example, `ChestRadar` uses its own 20 dB gain and `WristRadar` inherits the group's 10 dB. Use one number if every enabled Tx channel on a radio should have the same gain. If you use a list, give each channel a value. A setting omitted at both levels comes from the radio family's defaults.

### What is streamed and what is recorded

`components` decides which per-pair rows are **streamed** (and so plotted):
`["amplitude"]` (default) or `["amplitude", "phase"]`, where phase adds an
adjacent `<pair>_Phase` row.

The **recording** is written from the save stream. With `save_both_components`
true (the backend's default) and amplitude-only streaming, each save record is
*paired*: it carries amplitude and phase for every row, and the device's header
entry names them in `pair`. When `components` already streams phase, the two rows
are saved as they are. `save_iq` replaces amplitude/phase with I/Q in both cases.
So phase is recorded by default even when it is not plotted; set
`save_both_components: false` to record only what is streamed.

### Decimation

The recorded rate is `sample_rate / save_downsample_factor` (10 kHz at the
defaults) and the plotted rate `sample_rate / (save_downsample_factor ×
display_downsample_factor)`. See [the streaming path](../architecture/streaming.md).

## BIOPAC and microphone blocks

Both are `InstrumentBackend` groups driving one instrument. Their settings may be
given at the group level or inside one `hardware` entry; an entry's value wins,
and the group's `_HARDWARE_MIRRORED_PARAMS` are copied into every entry when a
setting changes in the UI, so both stay in step. Unlike the USRP, `hardware` keys
here are labels of your choosing, not names discovery reports.

For BIOPAC, `channels` is a list that says which analog inputs to turn on. For a microphone, it's the number of audio channels to open. A BIOPAC sends every acquired sample to the display, so its `display_downsample_factor` controls acquisition chunk size (up to 100 ms of samples). If you configure a second BIOPAC group on the same server, it will be refused at connect.

## Every key

Generated by `tools/schema_docs.py` from `datatypes/configuration/schema.py`.
Dotted keys sit inside a nested object (`calibration.enabled` is
`"calibration": {"enabled": …}`).

### Experiment (`EXPERIMENT`)

**Recording**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `enable_save` | bool | `false` | Save a recording whenever you press Start. |
| `save_dir` | folder | — | The folder recordings are saved in. When recording on another computer, this is a folder on that computer. |
| `file_name` | text | `""` | The recording's file name. If the file already exists, a number is added instead of overwriting it. |

**Plots**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `display_sources` | list of text | `[]` | Signals to plot as soon as the devices start, separated by commas, for example "BIOPAC: ECG, RF: Tx1Rx1". |
| `display_time_s` | int, between 1 and 30 | `10` | How many seconds of signal each plot shows. |
| `plot_rows` | int, between 1 and 4 | — | Rows in the plot grid. Leave it empty to fit the signals plotted at start. |
| `plot_columns` | int, between 1 and 3 | — | Columns in the plot grid. Leave it empty to fit the signals plotted at start. |

**Sound**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `audio_output_device` | text | — | The speaker routine audio plays through. Part of its name is enough. Leave it empty to use the computer's default. |

**Live statistics**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `features.statistics_snr` | bool | `true` | Work out the signal-to-noise ratio of calibration pulses. |
| `features.statistics_harmonics` | bool | `true` | Find the strongest frequencies in each signal. |

#### Routines (`routines`)

Timed recordings you can start from the Monitor's routine menu. Each one is saved as its own file, named after the recording and the routine.

**Routine**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `label` | text | `""` | The name shown in the routine menu. |
| `duration` | duration | — | How long it records: seconds (90), or "90s", "3m", "1h" or "2:30". |

**Instruction**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `instruction.type` | choice: `text`, `audio`, `video` | — | What the participant sees or hears while the routine runs. Leave it empty for no instruction. |
| `instruction.file` | file | `""` | The text, audio or video file to present. A relative path is taken from the folder this file is in. |
| `instruction.loop` | bool | `false` | Play audio or video again until the routine ends. |
| `instruction.font_size` | int, between 6 and 200 | `28` | Text size for text instructions. |
| `instruction.per_line_duration` | duration | — | Show text one line at a time, each for this long. Leave it empty to show the whole text at once. |
| `instruction.words_per_minute` | int, between 30 and 400 | — | Read the text as a teleprompter: the word to speak is highlighted at this pace. Takes the place of the time per line. |
| `instruction.output_device` | text | — | Speaker for this routine only, if it should differ from the experiment's. |

### USRP radios (`USRP`)

**Signal**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `signal_scheme` | choice: `cw`, `fmcw`, `pulsed_doppler` | `"cw"` | What the radios transmit: a steady tone (cw), repeating chirps (fmcw) or short pulses (pulsed_doppler). |
| `sample_rate` | number, more than 0 | `1000000` | Samples per second on each channel. |
| `carrier_freq` | number, more than 0 | `900000000` | The centre frequency, in Hz. |
| `rx_bandwidth_hz` | number, more than 0 | `5000000` | The receivers' analog filter width, in Hz, set on every radio so recordings match across radios. Radios with a fixed filter keep their own. |
| `components` | list of choice: `amplitude`, `phase` | `["amplitude"]` | What to plot for each transmitter–receiver pair: amplitude, phase or both. |

**Recording**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `save_downsample_factor` | int, at least 1 | `100` | Data saved to disk is downsampled by this factor, i.e. saving is done at Sample Rate / this value. |
| `display_downsample_factor` | int, at least 1 | `10` | Recorded data is downsampled by this factor for live display, i.e. live display is done at Recording Rate / this value. |
| `save_both_components` | bool | `true` | Record amplitude and phase for every pair, even if only amplitude is plotted. |
| `save_iq` | bool | `false` | Record the raw I and Q values instead of amplitude and phase. |

**Receive filter** — The filter's width is set for each radio, under Radios.

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `if_filter_type` | choice: `ellip`, `butter` | `"butter"` | The filter design: Butterworth (smoother; the width is its -3 dB band) or elliptic (sharper; the width is its 0.01 dB ripple band, so it passes about three times more). |
| `if_filter_order` | int, between 1 and 10 | `2` | Higher orders cut off more sharply. |

**Plot filter**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `display_filter_type` | choice: `off`, `low`, `high`, `band` | `"off"` | Smooths what you see on the plots. Recordings are never filtered. |
| `display_filter_low` | number, more than 0 | `0.5` | Frequencies below this are removed, in Hz. |
| `display_filter_high` | number, more than 0 | `40.0` | Frequencies above this are removed, in Hz. |
| `display_filter_order` | int, between 1 and 10 | `3` | Higher orders cut off more sharply. |

**Channel map**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `channel_map.layout` | choice: `full_nxn`, `hybrid_mimo`, `custom` | `"full_nxn"` | full_nxn measures every transmitter with every receiver. hybrid_mimo measures only the channels below. custom measures only the pairs you list under Custom pairs. |
| `channel_map.mimo.tx_global` | list of int, at least 0 | — | For hybrid_mimo: the transmitters to measure. Channels are counted across every radio in the group, starting from 0. |
| `channel_map.mimo.rx_global` | list of int, at least 0 | — | For hybrid_mimo: the receivers to measure. Channels are counted across every radio in the group, starting from 0. |

**Calibration pulses**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `calibration.enabled` | bool | `false` | Send bursts of calibration pulses. |
| `calibration.shape` | choice: `triangle`, `sawtooth`, `rectangle` | `"triangle"` | The shape of each pulse. |
| `calibration.num_pulses` | int, at least 1 | `5` | Pulses in each burst. |
| `calibration.pulse_duration_s` | number, more than 0 | `0.1` | How long one pulse lasts, in seconds. |
| `calibration.packet_spacing_s` | number, more than 0 | `1.0` | Time from the start of one burst to the start of the next, in seconds. |
| `calibration.envelope_freq_hz` | number, more than 0 | `10.0` | Pulses per second. Only used when the pulse length is not set. |
| `calibration.modulation_depth` | number, between 0 and 1 | `0.2` | How strongly the pulses change the signal, from 0 to 1. |
| `calibration.envelope_offset` | number | `0.0` | A constant added to the pulse shape. |
| `calibration.inject_channels` | list of int, at least 0 | `[0]` | The transmitters that send pulses. Channels are counted across every radio in the group, starting from 0. |
| `calibration.record_reference` | bool | `true` | Plot and record the pulse shape itself, as a reference signal. |

**DPIC balancing**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `dpic_balance.auto_on_start` | bool | `false` | Balance every time you press Start. |
| `dpic_balance.time_budget_s` | number, more than 0 | `120.0` | The longest a balance may take, in seconds. |
| `dpic_balance.amplitude_target` | number, between 0 and 1 | `0.5` | The signal level gains are adjusted towards, from 0 to 1. |
| `dpic_balance.amplitude_tolerance` | number, between 0 and 1 | `0.05` | How close to the target is close enough. |
| `dpic_balance.coarse_phase_step_deg` | number, more than 0 | `6.0` | Phase step of the first, coarse search, in degrees. |
| `dpic_balance.coarse_amplitude_step` | number, more than 0 | `0.05` | Amplitude step of the coarse search. |
| `dpic_balance.coarse_probe_amplitude` | number, between 0 and 1 | `0.1` | Amplitude used while searching for the phase. |
| `dpic_balance.phase_step_deg` | number, more than 0 | `0.2` | Phase step of the fine search, in degrees. |
| `dpic_balance.amplitude_step` | number, more than 0 | `0.001` | Amplitude step of the fine search. |
| `dpic_balance.max_amplitude` | number, between 0 and 1 | `1.0` | The strongest cancelling signal to try, from 0 to 1. |
| `dpic_balance.parallel_devices` | bool | `true` | Balance loops on different radios at the same time. |
| `dpic_balance.settle_time_s` | number, at least 0 | `0.02` | Pause after each change before measuring, in seconds. |
| `dpic_balance.coarse_settle_time_s` | number, at least 0 | `0.2` | Time spent on each coarse step, in seconds. |
| `dpic_balance.fine_settle_time_s` | number, at least 0 | `0.1` | Time spent on each fine step, in seconds. |
| `dpic_balance.stage_settle_time_s` | number, at least 0 | `0.5` | Pause after each search stage, in seconds. |
| `dpic_balance.gain_step_db` | number, more than 0 | `1.0` | How much gains change per step, in dB. |
| `dpic_balance.gain_settle_time_s` | number, at least 0 | `0.25` | Pause after each gain change, in seconds. |
| `dpic_balance.max_gain_steps` | int, at least 0 | `60` | The most gain steps to try before giving up. |
| `dpic_balance.read_timeout_s` | number, at least 0 | `0.0` | The shortest time to wait for a fresh measurement, in seconds. |

**FMCW chirps** — Used when the signal is "fmcw".

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `fmcw.chirp_start_hz` | number, more than 0 | `50000` | Where each chirp starts, in Hz above the carrier. |
| `fmcw.chirp_end_hz` | number, more than 0 | `150000` | Where each chirp ends, in Hz above the carrier. |
| `fmcw.chirp_duration_s` | number, more than 0 | `0.001` | How long each chirp lasts, in seconds. |
| `fmcw.idle_time_s` | number, more than 0 | `0.001` | Silence between chirps, in seconds. |

**Pulsed Doppler** — Used when the signal is "pulsed_doppler".

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `pulsed_doppler.pulse_width_s` | number, more than 0 | `1e-05` | How long each pulse lasts, in seconds. |
| `pulsed_doppler.pulse_repetition_interval_s` | number, more than 0 | `0.001` | Time from one pulse to the next, in seconds. |
| `pulsed_doppler.doppler_if_hz` | number, more than 0 | `100000` | The offset the pulses are sent at, in Hz. |

**Every radio** — Settings shared by every radio. A radio's own setting takes priority.

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `rx_antenna` | text | — | The receive port, such as "RX2". Leave it empty for RX2. |
| `tx_antenna` | text | — | The transmit port, such as "TX/RX". Leave it empty for TX/RX. |
| `device_args` | text | — | Extra options passed to UHD, such as "num_recv_frames=1024". Separate several with commas. |
| `clock` | choice: `internal`, `external`, `gpsdo` | `"internal"` | Where the radio gets its 10 MHz reference. Use "external" when one radio transmits and another receives, so they stay in step. |
| `pps` | choice: `internal`, `external`, `gpsdo` | `"internal"` | Where the radio gets its once-a-second timing pulse. "external" lines up several radios exactly. |
| `cpu_format` | text | `"fc32"` | The sample format used on this computer. |
| `wire_format` | text | `"sc16"` | The sample format sent over the cable. |

#### Radios (`hardware`)

The radios in this group. Their channels are numbered one after another, in this order.

**Channels**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `serial` | text | — | The radio's serial number. Only needed if this computer does not know the radio by its name yet. |
| `tx_channels` | list of int, at least 0 | — | Which transmit channels to use, starting from 0. Leave it empty to use the radio model's usual value. |
| `rx_channels` | list of int, at least 0 | — | Which receive channels to use, starting from 0. Leave it empty to use the radio model's usual value. |

**Levels per channel**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `if_freq` | list of number, at least 0 | — | Each transmitter's offset from the carrier, in Hz, one per transmit channel. Give each transmitter its own. Leave it empty for 10 %, 15 %, 20 % … of the sample rate. |
| `if_filter_bw` | list of number, at least 1 | `5000` | How wide the receive filter around each transmitter's offset is, in Hz. |
| `tx_gain` | list of number, at least 0 | — | Transmit gain for each channel, in dB. Leave it empty to use the radio model's usual value. |
| `rx_gain` | list of number, at least 0 | — | Receive gain for each channel, in dB. Leave it empty to use the radio model's usual value. |
| `tx_amplitude` | list of number, between 0 and 1 | — | Transmit level for each channel, from 0 to 1. Leave it empty for full level. |
| `tx_phase` | list of number, between -360 and 360 | — | Transmit phase for each channel, in degrees. Leave it empty for 0. |

**Ports and timing**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `rx_antenna` | text | — | The receive port, such as "RX2". Leave it empty for RX2. |
| `tx_antenna` | text | — | The transmit port, such as "TX/RX". Leave it empty for TX/RX. |
| `rx_subdev` | text | — | UHD's name for the receive front ends. Leave it empty to use the radio model's usual value. |
| `tx_subdev` | text | — | UHD's name for the transmit front ends. Leave it empty to use the radio model's usual value. |
| `device_args` | text | — | Extra options passed to UHD, such as "num_recv_frames=1024". Separate several with commas. |
| `clock` | choice: `internal`, `external`, `gpsdo` | `"internal"` | Where the radio gets its 10 MHz reference. Use "external" when one radio transmits and another receives, so they stay in step. |
| `pps` | choice: `internal`, `external`, `gpsdo` | `"internal"` | Where the radio gets its once-a-second timing pulse. "external" lines up several radios exactly. |

#### DPIC loops (`channel_map.dpic`)

Each loop uses one transmitter to cancel another's leakage into a receiver. The cancelling transmitter stops being plotted. Channels are counted across every radio in the group, starting from 0.

**Loop**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `inject_tx` | int, at least 0 | — | The transmitter that cancels. |
| `measure_tx` | int, at least 0 | — | The transmitter being cancelled. |
| `measure_rx` | int, at least 0 | — | The receiver it is cancelled at. |

#### Custom pairs (`channel_map.pairs`)

The transmitter–receiver pairs to measure when the layout is "custom". Channels are counted across every radio in the group, starting from 0.

**Pair**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `tx` | int, at least 0 | — | The transmitter. |
| `rx` | int, at least 0 | — | The receiver. |
| `label` | text | — | The name to plot it under. Leave it empty for names like "Tx1Rx1". |

### BIOPAC unit (`BIOPAC`)

**Unit**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `model` | choice: `MP36`, `MP150`, `MP160` | `"MP36"` | Your BIOPAC model. |
| `connection_type` | choice: `10`, `11` | — | How the unit is connected. Leave it empty for the model's usual connection. |
| `port` | text | `"auto"` | "auto" to find the unit, a port such as "COM3", or its IP address. |
| `mpdev_path` | file | — | Where mpdev.dll is, if Windows cannot find it by itself. |
| `device_code` | int, at least 0 | — | BIOPAC's code for your unit. Only set this if the unit will not connect otherwise. |

**Channels**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `sample_rate` | number, more than 0 | `1000` | Samples per second. |
| `channels` | list of int, between 0 and 1 | `[1, 1, 1, 1]` | One entry per input: 1 to record it, 0 to skip it. |
| `labels` | list of text | — | Names for the inputs you record, in order. Leave it empty for Ch1, Ch2 … |

**Advanced**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `save_downsample_factor` | int, at least 1 | `1` | Recordings keep one sample in this many. |
| `display_downsample_factor` | int, at least 1 | `10` | How many samples are collected before the plots update. |
| `latency_s` | number, at least 0 | `0.0` | The unit's measured delay, in seconds, taken off every timestamp. |

### Microphone (`MICROPHONE`)

**Input**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `device` | number or text | `"default"` | "default", or part of the input's name, such as "headset". |
| `sample_rate` | number, more than 0 | `16000` | Samples per second. If the input cannot do this, the nearest rate it can do is used. |
| `channels` | int, at least 1 | `1` | How many channels to record. |
| `gain` | number, more than 0 | `1.0` | Makes the signal louder (above 1) or quieter (below 1). |
| `labels` | list of text | — | Channel names. Leave it empty for Audio, or Audio1, Audio2 … |

**Advanced**

| Key | Kind | Default | Meaning |
| --- | --- | --- | --- |
| `frames_per_read` | int, at least 0 | `0` | Samples collected per read. 0 means a tenth of a second. |
