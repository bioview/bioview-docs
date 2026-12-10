# User Guide

Start with [Your first recording](first-recording.md) to check a microphone, record a signal and mark an event. For a study with several instruments, choose an [example configuration](examples.md) and replace the device names and recording folder with those on the acquisition computer.

## From study design to recording

The study configuration (`.bvi`) specifies what to acquire. The recording (`.bvr`) contains the samples, timing information and events from a run.

--8<-- "includes/diagrams/study-workflow.html"

| File | What it is | How you make or change it |
| --- | --- | --- |
| `.bvi` | Your study's configuration: which devices, their settings, where to save, what to plot, timed routines. Plain JSON text. | [BVI Editor](bvi-editor.md), any text editor, or the Monitor's **Configure** button. See [Writing a .bvi file](bvi-files.md). |
| Instruction files | Text, audio or video shown to the participant during a [routine](bvi-files.md#routines). | Any editor; name them in the `.bvi`. |
| `.bvr` | A recording. One per session (or one per routine run). | Written by the server when you record in the Monitor. The Viewer saves processed copies beside it. |
| `*_Processed.bvr` | A copy of a recording with your filtering applied. | Viewer → **Save processed**. |
| `.csv` | Plotted traces as time/value columns, for spreadsheets or other tools. | Viewer → **Export CSV**. |
| Preset `.json` | A saved preprocessing chain, to apply the same filtering to every participant. | Viewer → **Save preset** / **Load preset**. |

## The apps

| App | Use it to | Guide |
| --- | --- | --- |
| **Monitor** | Connect to devices, watch live signals, mark events and record. | [The Monitor](monitor.md) |
| **BVI Editor** | Create or change a `.bvi` with a form that lists every setting. | [The BVI Editor](bvi-editor.md) |
| **Configurator** | See which devices a computer has attached, and name your radios. | [The Configurator](configurator.md) |
| **Viewer** | Open a recording, filter and measure it, export it. | [The Viewer](viewer.md) |
| **Server** | Let another computer record from the devices attached to this one. | [Recording from another computer](remote.md) |

All five are installed together and appear in your Start menu, Applications
folder or app launcher.

## Words used in this guide

Block
:   One section of a `.bvi` file. There is one **Experiment** block and one block
    per **device group**.

Device group
:   One or more devices of the same kind that run together, such as two USRPs
    used as one four-channel radar, or one BIOPAC unit. The block's name (for
    example `RF` or `BIOPAC`) is the group's name everywhere in BioView.

Source
:   One signal stream from a device group, represented by a plot: a BIOPAC
    channel (`BIOPAC: ECG`), a radar transmit/receive pair (`RF: Tx1Rx1`), an
    audio channel (`MIC: Audio`). Sources are always written `Group: Source`.

Routine
:   A timed recording, optionally with instructions for the participant,
    started from the Monitor's routine menu.

## Where to go next

1. [Install BioView](../home/installation.md) and the drivers for your devices.
2. Set up your devices: [USRP](devices/usrp.md), [BIOPAC](devices/biopac.md),
   [microphone](devices/microphone.md).
3. Follow [Your first recording](first-recording.md).
4. Adapt one of the [example configurations](examples.md) to your study.
