# Microphones

You can start with the microphone already in your computer! You can also use USB headsets or any equivalent audio interface :) 

## Usage Example

```json
"MIC": {
    "type": "MICROPHONE",
    "device": "headset",
    "sample_rate": 16000,
    "channels": 1,
    "labels": ["Speech"]
}
```

| Setting | What it does | Default |
| --- | --- | --- |
| `device` | Which input: `"default"`, part of its name (`"headset"`, `"USB"`), or its index. | `"default"` |
| `sample_rate` | Samples per second. If the input does not support it, a rate it does support is used, and the Monitor says which. | 16000 |
| `channels` | How many channels to record (2 for a stereo input). | 1 |
| `gain` | Multiplier on the samples. Adjustable while recording. | 1.0 |
| `labels` | Channel names. | `Audio`, or `Audio1`, `Audio2` … |

The backend sends audio to the recorder and Monitor at the input rate. If you're unsure what to put in `device`, look up the input's name in the Configurator.

## Choosing the input

Routines can play audio or show text to the participant while the microphone records. If the computer has more than one speaker (HDMI monitors count), set `audio_output_device` in the Experiment block so that instructions play where the participant can hear them. See the [speech example](../guide/examples.md#speech-with-a-microphone-and-emg).

* Specify the input explicitly for a study. `"default"` follows the operating system's current selection, which may change between sessions.
* **Loopback** inputs, such as "Stereo Mix" and "What U Hear", record the computer's output and may therefore capture routine instructions. BioView excludes them from automatic fallback selection, but respects an explicit selection or the operating-system default.
* If no default input is available, BioView tests candidate inputs in sequence and reports the first one that opens successfully.

## Silence warning

If the Monitor warns about silence, check the selected input, mute control and gain. It warns after five seconds of digital zeros, so the warning can also appear if the input really is quiet. Try making a sound near the microphone and check that the trace moves - if not, you might need to fix your mic.