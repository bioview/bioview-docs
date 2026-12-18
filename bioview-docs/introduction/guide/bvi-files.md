# Designing an Experiment

BioView experiments are specified using a `.bvi` file. This is essentially a validated JSON file which tells BioView what the study should look like (which devices to use, what to plot, where to put the recording, and more). You can either set it up using the [BVI Editor](../apps/bvi-editor.md) or write the JSON yourself (just make sure to save it with the correct extension). If you already know which instruments you're using, you can choose to [start with a file you can adapt.](examples.md)

## File Structure

Each device (or group of devices working together) must be specified as its own named block. Within the clock, we put settings (which will be validated depending upon device type) that apply to the entire study including all [timed modes](../apps/monitor.md#routines). For example, below is a complete file with just one microphone. Further, the `display_sources` entry tells the Monitor to open with a plot for `MIC: Channel 1` when the devices start.

```json
{
    "Experiment": {
        "type": "EXPERIMENT", 
        "display_sources": ["MIC: Channel 1"]
    },
    "MIC": {
        "type": "MICROPHONE", 
        "labels": ["Channel 1", "Channel 2"],
    }
}
```

A few things that may be useful to note -

* The **name** of a block (`MIC` in this example) is user-defined. It identifies the group in plot titles (`RF: Tx1Rx1`), the status bar and the recording.
* `type` identifies the type of the block. Use `EXPERIMENT` for study-wide settings or choose one of the [supported device types](../devices/index.md) for acquisition.
* You can have several groups of one device type, such as two USRP groups on different frequencies. The exception is Experiment blocks which are limited to one per study configuration.

Be extra careful when editing JSON manually - any invalid keys will not be read and syntax errors may cause subsequent keys to fall back to default values. *Of course, errors will be listed outright in Monitor's logs so you won't be left in the dark.*

## Block Description

Find below a brief descriptive example of different types of blocks. Of course, these are only indicative and may not always be up-to-date or fully comprehensive owing to the large number of configuration variables present. As above, try using the Editor for everything.

### Experiment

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

#### Routines

If every participant should spend the same amount of time on a task, put it in a routine. You can also give the participant a text, audio or video prompt. The Monitor lists the routines under **Run Routine…**. You can still use **Start** to record a baseline of whatever length you need.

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

## Device Blocks

The examples below show the settings you'll typically start with. For the full list and defaults, see [Key Reference](../../protocol/experiment-schema.md#key-reference).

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

=== "Microphone"

    ```json
    "MIC": {
        "type": "MICROPHONE",
        "device": "headset",
        "sample_rate": 16000,
        "labels": ["Speech"]
    }
    ```

## Updating Configuration Files

`.bvi` files can be edited offline using the Editor or by using the **Configure** button in Monitor. In both cases, the new file will need to be loaded in for changes to take effect. Broadly, both draw from the same shared UI... it's just that one is implemented as a standalone app and the other stays as a modal. 
