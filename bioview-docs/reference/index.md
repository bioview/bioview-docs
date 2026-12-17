# Protocol

Say your study has a BIOPAC block called `Physio` with a channel labelled `ECG`. That group name goes from the `.bvi` to the server and the saved file, and you see `Physio: ECG` in the Monitor. This section explains what each part needs to know along the way, from configuration keys to the timestamps in the recording.

## Before acquisition

| Question | Specification |
| --- | --- |
| Which identifiers, channel indices and units does BioView use? | [Naming, units and source identity](../architecture/conventions.md) |
| Which keys belong in a study file and how are defaults resolved? | [Study configuration (.bvi)](configuration.md) |
| How do the Editor and configuration reader validate a block? | [Configuration schema and validation](bvi-schema.md) |

## Interpreting a radio channel

If you're looking at a row called `Tx1Rx1`, use the channel map to find which physical ports it came from. Then look up how the waveform was demodulated or how a cancellation loop used an extra transmitter. [Channel addressing and MIMO](usrp.md#channel-addressing-and-mimo) · [Waveforms and demodulation](signal-schemes.md) · [DPIC](dpic.md)

## During and after acquisition

Use [TCP messages and framing](protocol.md) to interpret a command, reply or live display frame. Use the [recording file format](bvr-format.md) to recover a device's saved rows, sample rate, gaps and events from a `.bvr`. The [data flow overview](../data-flow/index.md) traces where each representation is produced.

<span id="adding-a-device-backend"></span>
For the hardware implementation that supplies these fields, see [Adding a device backend](../architecture/adding-a-backend.md).
