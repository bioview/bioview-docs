# Example configurations

Pick an example that's close to your setup and open it in the BVI Editor. There are a few things you'll almost always change before running it.

1. Set `save_dir` to a folder on the acquisition computer and give the run a `file_name`.
2. If you're using radios, replace the names under `hardware` with the ones you see in the Configurator.
3. If the file defines routines with instructions, put those text or media files where the configuration says to look for them.

[BVI Editor](../apps/bvi-editor.md) · [Configurator](../apps/configurator.md)

## Physiology

### ECG and respiration with a BIOPAC MP36

[Download `ecg_respiration_biopac.bvi`](../../examples/ecg_respiration_biopac.bvi){ download }

Use this if you're recording ECG and respiration on two inputs at 1 kHz. You can run the baseline or start a paced-breathing routine that shows the participant one line from `paced_breathing.txt` every five seconds.

```json
--8<-- "examples/ecg_respiration_biopac.bvi"
```

* `channels: [1, 1, 0, 0]` records inputs 1 and 2; `labels` names them in order.
* `instructions/paced_breathing.txt` sits next to the `.bvi`. Write one cue per
  line ("Breathe in", "Breathe out", …).
* Each routine saves to its own file: `P01_Baseline.bvr`, `P01_PacedBreathing.bvr`.

### Speech with a microphone and EMG

[Download `speech_mic_biopac.bvi`](../../examples/speech_mic_biopac.bvi){ download }

A headset microphone recorded beside one BIOPAC EMG channel, with a word list shown
three seconds per word and an audio story played through the named speakers.

```json
--8<-- "examples/speech_mic_biopac.bvi"
```

* `"device": "headset"` picks the first input whose name contains "headset". The
  Configurator lists the exact names.
* Audio and BIOPAC samples land in the same recording on the same time axis; there
  is no separate `.wav` to line up.
* `audio_output_device` keeps the story off a monitor's HDMI speakers.

## RF sensing

### Continuous-wave radar with one B210

[Download `cw_radar_single_b210.bvi`](../../examples/cw_radar_single_b210.bvi){ download }

One transmit and one receive channel at 915 MHz, plotting both the amplitude and the
phase of the received tone, the usual starting point for respiration and heartbeat
sensing.

```json
--8<-- "examples/cw_radar_single_b210.bvi"
```

* The radio samples at 1 MHz; `save_downsample_factor: 100` records at 10 kHz and
  `display_downsample_factor: 10` plots at 1 kHz.
* `components` decides what is **plotted**. Amplitude and phase are both
  **recorded** for every pair either way (see [USRP](../devices/usrp.md#usage-example)).

### 4×4 MIMO with two B210s

[Download `mimo_two_b210.bvi`](../../examples/mimo_two_b210.bvi){ download }

Two radios act as one group with four transmitters and four receivers, giving
sixteen radar sources `Tx1Rx1` … `Tx4Rx4` (plus the calibration reference
`CalRef_Tx1`).

```json
--8<-- "examples/mimo_two_b210.bvi"
```

* Channels are numbered across radios in the order they are listed: RadioA's are
  Tx1–Tx2 and Rx1–Rx2, RadioB's Tx3–Tx4 and Rx3–Rx4.
* Each transmitter has its own IF so the receivers can tell them apart.
* A signal sent by one radio and received by the other is only phase-stable when
  both share a 10 MHz reference and PPS. Connect them and keep `clock` and `pps`
  on `"external"`; without that cable, set both to `"internal"`, and the Monitor
  warns which sources cross radios.

### Direct-path cancellation (DPIC) on one B210

[Download `dpic_cancellation_b210.bvi`](../../examples/dpic_cancellation_b210.bvi){ download }

The second transmitter radiates an anti-phase copy of the first, cancelling the
strong direct leakage into the receiver so small target changes are not swamped.

```json
--8<-- "examples/dpic_cancellation_b210.bvi"
```

* `hybrid_mimo` measures only Tx1→Rx1; Tx2 is reserved for cancellation and is
  not plotted.
* The cancelling transmitter must use the **same IF** as the one it cancels.
* `auto_on_start` balances at every Start (up to two minutes, set by
  `time_budget_s`); you can also press **Balance** in the device panel while streaming.
  See [DPIC](../../architecture/backend/usrp.md#direct-path-interference-cancellation-dpic) for how the search works.

### FMCW chirps

[Download `fmcw_b210.bvi`](../../examples/fmcw_b210.bvi){ download }

```json
--8<-- "examples/fmcw_b210.bvi"
```

The radio repeats a 1 ms chirp from 50 to 450 kHz above the carrier, with 0.5 ms
of silence between chirps. See [radio waveforms and demodulation](../../architecture/backend/usrp.md#radio-waveforms-and-demodulation) for the other modes.

## Multimodal

### Radar, BIOPAC and microphone together

[Download `multimodal_radar_biopac_mic.bvi`](../../examples/multimodal_radar_biopac_mic.bvi){ download }

If you want radar, physiology and audio in a single run, this file puts all three on the same recording timeline and keeps each device's own saved sample rate.

```json
--8<-- "examples/multimodal_radar_biopac_mic.bvi"
```

* Settings left out take their defaults: the BIOPAC samples at 1 kHz, the
  microphone at 16 kHz on the system's default input.
