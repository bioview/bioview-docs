# Microphone backend

A stereo input gives you two rows, one per channel. `MicrophoneBackend` opens the input through PortAudio using `sounddevice`, and the acquisition worker delivers those rows to both the recorder and the Monitor at the rate the device accepts. If you're trying to choose an input, start with the setup guide. [Microphone setup](../guide/devices/microphone.md)

## Configuration

Keys and defaults are in the [configuration reference](configuration.md#microphone-microphone).
`channels` is a count, not BIOPAC's input-enable mask. Audio is saved and sent
for display at the negotiated rate; it has no `save_downsample_factor` or
`display_downsample_factor`.

## Naming the input

`device` accepts:

* `"default"` or an omitted value: the host's default input;
* an integer: a PortAudio input index;
* a discovery key: the sanitized name shown by BioView, such as `Headset_Microphone_USB`;
* a case-insensitive substring of the host's input name, such as `"headset"`.

Discovery replaces punctuation with underscores. If sanitized keys collide,
the later key gets an index suffix. Explicitly named inputs are used as requested;
if they will not open, the error names that input rather than substituting another.

### When there is no default input

The fallback checks non-loopback candidates by opening a stream. It chooses the
first usable input and logs which one it chose. If none opens, the error lists
the rejected inputs and the available names.

Loopbacks such as **Stereo Mix** and **What U Hear** record the computer's output,
which may include participant instructions. The fallback excludes them by name.
An operating-system default or an explicitly selected device is still respected,
so check your input and preview it before recording.

## Silence detection

After five seconds of digital silence, the backend logs a warning once per
streaming run. The stream may be healthy while the input is muted, unplugged,
or set to zero gain. A genuinely quiet input can also produce silence.
The backend reports when a signal returns.

## Negotiating the sample rate

The backend first tries the requested rate. If the input cannot open at that
rate, it tries the device's native rate, then 48, 44.1, 32, 22.05, 16, 11.025,
and 8 kHz. A fallback is reported in the log. Samples are captured at the
negotiated rate without resampling.

If you ask for 16 kHz and the input opens at 44.1 kHz, the file should still play back at the right speed. Rate negotiation runs in the parent process before it advertises the sources. Both `display_rate` and the recording metadata get the achieved 44.1 kHz rate.

??? note "Why the probe opens a stream"

    A format check can succeed while opening the input fails. Earlier Windows
    observations on a Realtek device found both a FrontMic input that passed
    `check_input_settings` but would not open and a Stereo Mix input with the
    opposite result. These are host-specific observations, not a guarantee
    about every device. BioView therefore tests candidate settings by briefly
    opening and closing an input stream.

??? note "Why BioView keeps the negotiated rate"

    Resampling across chunks requires persistent filter state to avoid boundary
    artifacts. Keeping the negotiated rate preserves the captured samples and
    avoids that extra processing in the acquisition path. The Viewer can
    resample a processed copy later.

## Timing

PortAudio's `inputBufferAdcTime` timestamps the first sample in a callback buffer
on the stream clock. BioView compares it with `currentTime` to estimate capture
delay, then subtracts that delay from the host timestamp. If the host leaves
those values unset, it uses the buffer duration and reported input latency.

This places audio on the recording's time axis without treating callback arrival
as capture time. Accuracy depends on the host's timestamps and latency estimate;
it does not imply a shared clock with the other devices.

## Capture and loss

The PortAudio stream opens at Start and closes at Stop. Its callback copies
frames and the capture timestamp into a bounded queue. The acquisition worker
then handles conversion, gain, silence detection, and save/display delivery.

If the host overflows or a chunk is lost before conversion, look for a capture-loss warning. Those losses can happen before the emitted-sample counter advances, so some won't show up as gaps by sample index. Check the log as well as the file if you're assessing completeness.

If a converted chunk is dropped by the save queue, its sample indices have
already been counted. The writer can detect that loss as a gap. See
[the streaming path](../architecture/streaming.md#bounded-queues-and-drop-policy).

## Display cost

All captured samples enter the display path. A 44.1 kHz input sends more samples
than a typical 1 kHz physiological stream. If GUI rendering falls behind, try
fewer visible plots or a shorter display window. Hiding a plot does not reduce
the audio capture rate or the saved samples.

## Availability

The registry checks that PortAudio can enumerate devices and reports a reason
when the backend is unavailable. A group is available when the host has an
input. As with BIOPAC, `hardware` entry names are user-chosen labels; the
`device` setting selects the operating-system input.
