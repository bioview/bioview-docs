# Microphone backend

To enable audio input, `MicrophoneBackend` relies upon Python's `sounddevice` module which bases itself on OS-native calls for acquiring data. It emits one row per input channel and the same negotiated sample rate is used for both saving and display throughout BioView, without downsampling. See [microphone setup](../../introduction/devices/microphone.md) for selecting an input and [configuration](../../protocol/experiment-schema.md#key-reference-microphone) for keys and defaults.

BioView makes a best effort to skip loopback devices and test audio inputs by opening streams before rejecting specified sources but a misconfiguration can genuinely happen if the user so desires. To ensure audio device is working, BioView tries to detect silences by applying a gain, and comparing each chunk's peak absolute amplitude with a floor of `1e-6`. It logs one warning after five seconds below the threshold and resets the detector when a chunk exceeds it.

## Negotiating the sample rate

The backend first tries the requested rate. If the input cannot open at that rate, it tries the device's native rate, then 48, 44.1, 32, 22.05, 16, 11.025, and 8 kHz. A fallback is reported in the log. Samples are captured at the negotiated rate without resampling.

If you ask for 16 kHz and the input opens at 44.1 kHz, the file should still play back at the right speed. Rate negotiation runs in the parent process before it advertises the sources. Both `display_rate` and the recording metadata get the achieved 44.1 kHz rate.

??? note "Why does the probe open a stream?"

    A format check can succeed while opening the input fails. Earlier Windows
    observations on a Realtek device found both a FrontMic input that passed
    `check_input_settings` but would not open and a Stereo Mix input with the
    opposite result. These are host-specific observations, not a guarantee
    about every device. BioView therefore tests candidate settings by briefly
    opening and closing an input stream.

??? note "Why does BioView keep the negotiated rate?"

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
[the streaming path](../../data-flow/streaming.md#bounded-queues-and-drop-policy).

## Display cost

All captured samples enter the display path. Hiding a plot can reduce GUI rendering work, while audio capture, recording, and delivery to the client continue at the negotiated rate.

## Availability

The registry checks that PortAudio can enumerate devices and reports a reason
when the backend is unavailable. A group is available when the host has an
input. As with BIOPAC, `hardware` entry names are user-chosen labels; the
`device` setting selects the operating-system input.
