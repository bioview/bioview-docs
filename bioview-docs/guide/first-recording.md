# Your first recording

Use a microphone to record a few seconds of audio and mark an event. You will need [BioView](../home/installation.md), an audio input and an existing folder for the recording.

## Prepare the study

1. Open the BVI Editor and create a new file. In the **Experiment** block, set **Recording folder** to your folder and **File name** to `first_session.bvr`. Leave **Save recordings** off for the preview.
2. Choose **Add block → Microphone** and keep the default input. The Editor names the group `MIC`.
3. In **Experiment**, set **Plot at start** to `MIC: Audio`. Save the study as `first_session.bvi`.

If you prefer to write the file as JSON, replace the example folder below with your own.

```json
{
    "Experiment": {
        "type": "EXPERIMENT",
        "save_dir": "C:/study/recordings",
        "file_name": "first_session.bvr",
        "display_sources": ["MIC: Audio"]
    },
    "MIC": {
        "type": "MICROPHONE",
        "device": "default",
        "labels": ["Audio"]
    }
}
```

## Check the input

1. Open `first_session.bvi` in the Monitor. Wait for the status bar to show **BioView Server Connected**, then select **Initialize**.
2. Once the microphone connects, leave **Record** off and press **Start**. Speak into the microphone and look for a change in the audio trace. If the plot is empty, select **MIC: Audio** under **Plot Sources**. If the trace stays flat, check the [input selection](devices/microphone.md#choosing-the-input).
3. Press **Stop**. You can now change the recording settings.

## Record and mark an event

Select **Record** and press **Start**. Check **Log** for the recording path or a warning if the server could not open the file. Say a short phrase, type a description and press **Mark Event** or Enter. Press **Stop** to finish.

## Check the file

Open `first_session.bvr` in the Viewer. Select the microphone channel under **Signals**. Click your marker in the **Events** list to inspect the audio around that time. If you repeat the recording, BioView adds a suffix such as `_2` to the new filename.

For a study with more than one instrument, choose an [example configuration](examples.md). The same preview and recording steps apply. If the devices are attached to a [remote server](remote.md), look for the recording on that computer.
