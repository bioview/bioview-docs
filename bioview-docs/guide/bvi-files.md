# Writing a .bvi file

Write a `.bvi` file to specify which devices take part in a study, what to show during acquisition and where to save the recording. Use the [BVI Editor](../apps/bvi-editor.md) or edit the JSON directly. The [examples](examples.md) include complete files for individual devices and multimodal studies.

## The shape of a file

Use one named block per device group. An Experiment block provides settings that apply to the whole study. For example, this complete file requests one microphone channel and asks the Monitor to plot it at startup.

```json
{
    "Experiment": {"type": "EXPERIMENT", "display_sources": ["MIC: Audio"]},
    "MIC": {"type": "MICROPHONE", "labels": ["Audio"]}
}
```

* The **name** of a block (`MIC` in this example) is user-defined. It
  identifies the group in plot titles (`RF: Tx1Rx1`), the status bar and the
  recording.
* `type` identifies the block as: `EXPERIMENT`, `USRP`, `BIOPAC` or `MICROPHONE`.
* You can have several groups of one type, such as two USRP groups on different
  frequencies. There is one Experiment block; if you leave it out, BioView uses
  defaults.

When editing JSON manually, enclose text in double quotes and lists in square
brackets. Omit a trailing comma after the final entry, and use lowercase `true`,
`false` and `null`. If parsing fails, the Monitor's log identifies the affected
line.

The Monitor checks the file before it starts the session. A misspelled key such as `tx_gian` prevents the configuration from loading. Open the file in the BVI Editor, correct the issue under **Checks**, then save and reopen it.

## Experiment block

```json
"Experiment": {
    "type": "EXPERIMENT",
    "enable_save": true,
    "save_dir": "D:/study/recordings",
    "file_name": "P01.bvr",
    "display_sources": ["BIOPAC: ECG", "RF: Tx1Rx1"],
    "audio_output_device": "Speakers",
    "routines": []
}
```

| Setting | What it does | Default |
| --- | --- | --- |
| `enable_save` | Record to disk whenever the stream runs. Same as the **Record** box. | `false` |
| `save_dir` | Folder for recordings, on the computer running the server. | none |
| `file_name` | Name of the recording. `_2`, `_3` … is added rather than overwrite a file. | none |
| `display_sources` | Plots to open as soon as the devices start. Write `"Group: Source"` or just the source name (`"ECG"`). Up to 12. | none |
| `display_time_s` | Duration of the visible plot window, in seconds (1–30). | 10 |
| `plot_rows`, `plot_columns` | Initial grid size, up to 4 rows by 3 columns. | fit initial sources |
| `audio_output_device` | Speaker that routine audio plays through. Part of its name is enough (`"Realtek"`). | system default |
| `routines` | Timed recordings, see [Routines](#routines). | none |

Saving needs both `save_dir` and `file_name`. If `save_dir` does not exist on the
server, the recording is written to the server's working folder and the
Monitor's log reports the resulting path.

### Routines

A routine is a recording of fixed length, optionally with instructions for the
participant. Routines appear in the Monitor's **Run Routine…** menu; free-running
recording with **Start** is always available as well.

```json
"routines": [
    {
        "label": "Baseline",
        "duration": "3m",
        "instruction": {
            "type": "text",
            "file": "instructions/baseline.txt",
            "font_size": 28,
            "per_line_duration": "5s"
        }
    },
    {
        "label": "Reading",
        "duration": 90,
        "instruction": { "type": "audio", "file": "instructions/read_aloud.mp3" }
    },
    { "label": "Rest", "duration": "2:00" }
]
```

| Setting | What it does |
| --- | --- |
| `label` | Name in the menu. The recording is saved as `<file_name>_<label>.bvr`, e.g. `P01_Baseline.bvr`. |
| `duration` | Seconds (`90`), or text: `"90s"`, `"3m"`, `"1h"`, `"2:00"`, `"1:30:00"`. |
| `instruction.type` | `text` (a window showing the file), `audio` (played, no window) or `video` (a window playing it). Leave out `instruction` for none. |
| `instruction.file` | The file, relative to the `.bvi` or a full path. |
| `instruction.font_size` | Text only. Default 28. |
| `instruction.per_line_duration` | Text only: show one line at a time, each for this long. With neither text pacing option set, the whole file is shown. |
| `instruction.words_per_minute` | Highlight successive words at 30–400 words per minute. This takes precedence over line timing. |
| `instruction.loop` | Audio and video: repeat until the routine ends. Default plays once. |
| `instruction.output_device` | Audio output for this routine only. |

A routine needs a recording folder and file name. Check its duration in the Editor and make sure the instruction file is accessible on the computer running the Monitor.

!!! warning "Name the speaker when the computer has more than one"
    A computer with HDMI audio on a monitor may play instructions to the monitor's
    speakers. Set `audio_output_device`; the Monitor's log lists the outputs it
    found when the file is opened.

## Device blocks

Each device type has its own page with setup steps and every setting:

* [USRP](devices/usrp.md): radar transmit/receive with one or more radios.
* [BIOPAC](devices/biopac.md): MP36, MP150, MP160 units.
* [Microphone](devices/microphone.md): any audio input.

A short version of each:

=== "USRP"

    ```json
    "RF": {
        "type": "USRP",
        "signal_scheme": "cw",
        "sample_rate": 1000000,
        "carrier_freq": 915000000,
        "hardware": {
            "MyB210": {
                "tx_channels": [0],
                "rx_channels": [0],
                "if_freq": [100000],
                "tx_gain": [40],
                "rx_gain": [40]
            }
        }
    }
    ```

    `hardware` lists your radios by the name the [Configurator](../apps/configurator.md)
    shows. Lists such as `tx_gain` have one value per channel.

=== "BIOPAC"

    ```json
    "BIOPAC": {
        "type": "BIOPAC",
        "model": "MP36",
        "sample_rate": 1000,
        "channels": [1, 1, 0, 0],
        "labels": ["ECG", "Resp"]
    }
    ```

    `channels` switches each analog input on (`1`) or off (`0`); `labels` names
    the inputs that are on, in order.

=== "Microphone"

    ```json
    "MIC": {
        "type": "MICROPHONE",
        "device": "headset",
        "sample_rate": 16000,
        "labels": ["Speech"]
    }
    ```

    `device` can be `"default"` or part of the input's name as the operating system
    shows it.

## Changing a configuration during a session

The Monitor's **Configure** button opens the loaded `.bvi` as an editable list.
**Apply** sends changed device settings to the running devices; settings that are
only read when a device opens (sample rate, channels, the radios in a group) take
effect at the next **Initialize**. The dialog identifies these deferred changes.
**Apply & Save** also writes the file. Most device settings, such as gains, can
also be changed live in the device panels.
