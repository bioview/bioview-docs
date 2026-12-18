# USRP backend

The `USRPBackend` is designed to work with groups of physical radios as a single unit, in order to support MIMO by default. These are handled using Ettus' `uhd` API, coupled with the respective Python bindings. A thing to note is that versions must match, i.e. if your installed `uhd` version is not the same as BioView's version, this backend will not load. Further, ensure that `UHD_IMAGES_DIR` is properly set as part of your USRP driver installation since things won't work without proper firmware images to load. For radios that retain their own images, the backend reports firmware mismatches with [recovery instructions](../../introduction/devices/usrp.md#firmware-and-fpga-images).

## Discovery and initialization

UHD discovery runs under a lock and caches results for one minute. BioView overlays aliases by serial number from `usrp_device_aliases` and resolves names through `usrp_serial_numbers`. Renaming a device clears the cache associated with the device. UHD discovers Ethernet radios over UDP and sizes transport frames for the link. You are allowed to override transport options with `device_args` at the group or radio level, which can be done using the [BVI Editor](../../introduction/apps/bvi-editor.md).

The backend reads back the achieved sample rate and tunes each channel before acquisition. Radios in one group must agree on the sample rate. The Monitor's **About your devices** dialog reports deviations the group can run with, such as a coerced rate or a pair spanning independently clocked radios.

## Configuration

| Scope | What belongs there |
| --- | --- |
| Group | `sample_rate`, `carrier_freq`, `signal_scheme`, capture and display settings, and the channel map. |
| Radio | Physical channels, gains, IFs, antennas, subdevice specifications, and clock sources. A value under `hardware` overrides an inherited group value for the same radio setting. |
| Per channel | A scalar applies to every enabled channel. A list must match the enabled channels in local order. |

Settings left out use defaults corresponding to the radio family type. With one radio, you can omit `hardware` and use `device_name` or the group ID.

## Channel addressing and MIMO

Suppose you have two radios in a group. Now, both radios can have a local Tx 0, so we get around it by creating a `channel_map` that assigns indices group-wide, following the hardware ordering in your `.bvi` file followed by channels in `tx_channels` and `rx_channels` order, starting at zero for each direction. Using this, we get data source labels like `Tx1Rx1`. An example is below -

--8<-- "includes/diagrams/channel-map.html"

There are 3 types of layouts supported within a group -

| Layout | Pairs emitted |
| --- | --- |
| `full_nxn` | All measurement transmitters against all measurement receivers. This is the default. |
| `hybrid_mimo` | The cross product of `mimo.tx_global` and `mimo.rx_global`. |
| `custom` | Exactly the pairs in `pairs`. Each pair may have a label. |

These layouts can be manually edited in editor or monitor for convenience.

!!! tip "Direct Path Cancellation"
    The automatic layouts exclude DPIC inject transmitters and receivers sharing their physical channel. Custom layouts keep the pairs you explicitly list. See the [two-radio configuration](../../introduction/guide/examples.md#44-mimo-with-two-b210s) and the [DPIC example](#direct-path-interference-cancellation-dpic) for how to set those up.

## Radio waveforms and demodulation

Set `signal_scheme` for the group. The receive worker filters and downconverts around each measurement transmitter's IF. With FMCW, it also uses the transmit chirp to dechirp the return.

--8<-- "includes/diagrams/usrp-waveforms.html"

Each tab contains a complete single-radio example. Use the radio name shown by your Configurator in place of `MyB210`.

=== "Continuous wave"

    **`cw`** transmits a fixed tone at the configured `if_freq`. The receive worker downconverts each selected Tx/Rx pair and averages complex samples over each save interval. It derives amplitude and unwrapped phase from that average.

    [Download the CW configuration](../../examples/cw_radar_single_b210.bvi){ download }

    ```json
    --8<-- "examples/cw_radar_single_b210.bvi"
    ```

=== "FMCW"

    **`fmcw`** sweeps the transmit offset from 50 to 450 kHz in 1 ms here, followed by 0.5 ms idle. The transmitter can reuse a cyclic buffer containing the chirp and idle interval.

    [Download the FMCW configuration](../../examples/fmcw_b210.bvi){ download }

    ```json
    --8<-- "examples/fmcw_b210.bvi"
    ```

=== "Pulsed Doppler"

    **`pulsed_doppler`** gates a fixed IF tone. This example sends a 10 µs pulse at 100 kHz above the carrier once every 1 ms.

    [Download the pulsed Doppler configuration](../../examples/pulsed_doppler_b210.bvi){ download }

    ```json
    --8<-- "examples/pulsed_doppler_b210.bvi"
    ```

CDMA has a waveform generator but no receive demodulator. The backend rejects that mode at connection.

### What is streamed and recorded

With `"components": ["amplitude", "phase"]`, the Monitor receives adjacent rows such as `Tx1Rx1` and `Tx1Rx1_Phase`. By default, it receives amplitude only while the writer stores a paired amplitude and phase record. Set `save_both_components: false` to save only streamed components. With `save_iq: true`, the slots carry I and Q, and the `_Phase` label denotes Q. After down-conversion, the worker subtracts the programmed static Tx phase. The recorded rate is the achieved sample rate divided by `save_downsample_factor`. The display path applies `display_downsample_factor` on top of that. For more, refer to [streaming and recording](../../data-flow/streaming.md)

## Calibration

Calibration adds a recurring amplitude modulation burst to selected transmitters in any of the three modes above. Use global Tx indices in `inject_channels`. The backend translates them to local indices before it sends the settings to each transmit worker.

--8<-- "includes/diagrams/usrp-calibration.html"

Here, three 100 ms triangle pulses repeat once a second.

```json
"calibration": {
  "enabled": true,
  "shape": "triangle",
  "num_pulses": 3,
  "pulse_duration_s": 0.1,
  "packet_spacing_s": 1.0,
  "modulation_depth": 0.2,
  "inject_channels": [0],
  "record_reference": true
}
```

`pulse_duration_s` takes precedence over `envelope_freq_hz`. The burst duration is the pulse count times the pulse duration, capped at `packet_spacing_s`. The Monitor can change the timings, depth and shape, or turn the overlay on and off while streaming. Enabling it disables cyclic Tx buffering so the worker can apply the burst to the right samples.

With `record_reference` enabled, each injecting transmitter exposes a `CalRef_Tx<n>` row for display and saving, even while the overlay is off.

## Direct-path interference cancellation (DPIC)

A strong direct Tx-to-Rx signal can swamp the smaller changes you're trying to measure. DPIC drives a second transmitter at the same IF and adjusts its complex weight to reduce the residual at the measurement receiver.

--8<-- "includes/diagrams/dpic-model.html"

The receiver sees `r(w) = d + h × w`, where `d` is the direct path, `h` is the injection path, and `w` sets injection amplitude and phase. Balance retunes the injection Tx to the measurement Tx's IF so both reach the same receive filter. The injection transmitter must share the measurement receiver's clock. For a loop spanning two radios, both radios must use a shared external reference.

### Configuration and controls

Specify the inject Tx, measurement Tx and measurement Rx by their global indices. For example, this layout uses global Tx 1 to cancel the direct path from global Tx 0 to Rx 0.

```json
"channel_map": {
  "layout": "hybrid_mimo",
  "mimo": {"tx_global": [0], "rx_global": [0]},
  "dpic": [{"inject_tx": 1, "measure_tx": 0, "measure_rx": 0}]
},
"dpic_balance": {
  "auto_on_start": false,
  "time_budget_s": 120
}
```

[Download the single-B210 DPIC configuration](../../examples/dpic_cancellation_b210.bvi){ download }

Select **Balance** in the Monitor while streaming, or set `auto_on_start` to launch it after the server acknowledges Start. The search runs in a background thread and publishes its current sweep and point through `GET_DEVICE_STATUS`. The backend rejects a second balance request while one is active. Cancel, Stop, disconnect and shutdown can interrupt the search between points. You can edit the channel map while stopped.

### How Balance finds the null

Balance adjusts measurement Tx and Rx gains together in 1 dB steps, then sweeps the digital injection phase and amplitude. The gain stage stops at the target band or its limits.

--8<-- "includes/diagrams/dpic-search.html"

Each point waits for samples captured after the setting change and scores the normalized mean baseband magnitude. That metric still works under `save_iq`, where the first component alone is signed. The balancer measures the null depth at the original gain before it adjusts the gain again.

By default, different radios balance in parallel while loops on one radio run in sequence. Each radio divides its `time_budget_s` among its own loops. Set `parallel_devices: false` for radios that cannot be adjusted independently. If time runs out, the backend retains the best measured point and logs a `truncated` result. See [all USRP keys](../../protocol/experiment-schema.md#key-reference-usrp) for the other sweep and gain settings.

??? note "Sweep timing and diagnostics"

    The gain adjustment runs before the search deadline. By default, coarse points settle for 200 ms, fine points for 100 ms, and each sweep winner for 500 ms, in addition to waiting for fresh data. At debug level, each sweep logs its planned, visited and measured points, its winner, and its elapsed time.

## Clocks and timing

With shared PPS, the backend resets the radio time counters on the next pulse edge. With internal timing, it issues a separate command to each radio. A shared 10 MHz clock reference limits drift between radios. The supported sources are `internal`, `external`, and `gpsdo`. An external reference must lock before the radio can open.

When a radio misses a block, the backend omits that interval across the group so its measurement rows stay aligned. The next buffer carries its original timestamp, and the missing interval appears as a gap in the sample index. See [Synchronicity](../../guarantees/synchronicity.md).
