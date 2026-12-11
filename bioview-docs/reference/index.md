# Protocol

A measurement passes through three representations in BioView. A study file describes which signals to acquire, a display frame identifies the channels reaching the Monitor, and a recording preserves the samples and their timing. The group name connects these representations. For example, a BIOPAC block named `Physio` can expose channel `ECG` as `Physio: ECG` in the Monitor.

## Before acquisition

| Question | Specification |
| --- | --- |
| Which identifiers, channel indices and units does BioView use? | [Naming, units and source identity](../architecture/conventions.md) |
| Which keys belong in a study file and how are defaults resolved? | [Study configuration (.bvi)](configuration.md) |
| How do the Editor and configuration reader validate a block? | [Configuration schema and validation](bvi-schema.md) |

## Interpreting a radio channel

The [USRP channel map](usrp.md#channel-addressing-and-mimo) identifies the physical transmitter and receiver that produce a row. The [waveform and demodulation reference](signal-schemes.md) explains how the backend derives its values. For a cancellation loop, the [DPIC reference](dpic.md) defines the measurement pair, injection channel and search parameters.

## During and after acquisition

Use [TCP messages and framing](protocol.md) to interpret a command, reply or live display frame. Use the [recording file format](bvr-format.md) to recover a device's saved rows, sample rate, gaps and events from a `.bvr`. The [data flow overview](../data-flow/index.md) traces where each representation is produced.

<span id="adding-a-device-backend"></span>
For the hardware implementation that supplies these fields, see [Adding a device backend](../architecture/adding-a-backend.md).
