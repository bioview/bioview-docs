# USRP radios

If your study uses RF sensing, a USRP group is where you describe the radios, the waveform and which transmit and receive channels to use. A plot named `RF: Tx1Rx1` is the signal from the first measurement transmitter to the first measurement receiver in the `RF` group. If you need more channels, you can put several radios in that same group.

Supported: **B200, B210, B200mini, B205mini** (USB), **N200, N210, X300, X310**
(Ethernet), **N300, N310, N320, N321** (Ethernet). Other models open with B210
defaults and BioView tells you which settings to supply.

## Setting up

1. Install BioView. The installers include the USRP driver (UHD 4.11) and the
   B2xx firmware; see [Installation](../../installation.md) if you run from
   source.
2. **USB radios (B2xx)**: plug in, preferably to a USB 3 port. On Windows the
   Ettus USB driver must be installed once.
3. **Networked radios (N2xx, X3xx, N3xx)**: see [below](#networked-radios).
4. Open the [Configurator](../../apps/configurator.md) and give each radio a name.

### Networked radios

If your Ethernet radio doesn't show up, check the address of the network adapter that's actually cabled to it. The computer and radio need to be on the same subnet.

1. Find the radio's address. Factory defaults are `192.168.10.2` (N2xx, X3xx 1 GbE,
   N3xx SFP0), `192.168.40.2` (X3xx 10 GbE) and `192.168.20.2` (N3xx SFP1).
2. Give the network adapter cabled to the radio a fixed address on the same
   network, such as `192.168.10.1`, mask `255.255.255.0`, no gateway.
3. On a 10 GbE link, enable jumbo frames (MTU 9000) on that adapter.
4. On Windows, mark that network as **Private**; on any system, allow UDP to and
   from the radio through the firewall.
5. On Linux, raise the network buffers once per boot:
   `sudo sysctl -w net.core.rmem_max=33554432 net.core.wmem_max=33554432`.

If BioView refuses a networked radio because its firmware does not match, the
message gives the exact commands to update it.

## A configuration

```json
"RF": {
    "type": "USRP",
    "signal_scheme": "cw",
    "sample_rate": 1000000,
    "carrier_freq": 915000000,
    "hardware": {
        "ChestRadar": {
            "tx_channels": [0, 1],
            "rx_channels": [0, 1],
            "if_freq": [100000, 150000],
            "tx_gain": [50, 50],
            "rx_gain": [40, 40]
        }
    }
}
```

This makes four radar sources, `Tx1Rx1`, `Tx2Rx1`, `Tx1Rx2` and `Tx2Rx2`, plus
`CalRef_Tx1`, the calibration reference for transmitter 1. The reference is
streamed and recorded unless you set `"calibration": {"record_reference": false}`.

### Group settings

| Setting | What it does | Default |
| --- | --- | --- |
| `signal_scheme` | `cw` (a tone per transmitter), `fmcw` (chirps) or `pulsed_doppler`. | `cw` |
| `sample_rate` | Samples per second per channel. | 1 000 000 |
| `carrier_freq` | Centre frequency in Hz. | 900 000 000 |
| `save_downsample_factor` | The recording is `sample_rate ÷ this`. | 100 (10 kHz) |
| `display_downsample_factor` | Plots thin the recorded rate by this again. Does not affect the file. | 10 (1 kHz) |
| `components` | What each pair plots: `["amplitude"]` or `["amplitude", "phase"]`. | amplitude |
| `clock`, `pps` | `"internal"`, `"external"` or `"gpsdo"` reference. | internal |
| `channel_map` | Which pairs are measured. See [Channel addressing and MIMO](../../reference/usrp.md#channel-addressing-and-mimo). | every Tx with every Rx |

### Per-radio settings (under `hardware`)

Lists hold one value per channel, in the order of `tx_channels` or `rx_channels`.
A single number instead of a list applies to every channel.

| Setting | What it does | Default |
| --- | --- | --- |
| `tx_channels`, `rx_channels` | Which of the radio's channels to use. | all of them |
| `if_freq` | Each transmitter's offset from the carrier, Hz. Give each transmitter a different one. | 10 %, 15 %, 20 % … of `sample_rate` |
| `if_filter_bw` | Receive filter width around each IF, Hz. | 5 000 |
| `tx_gain`, `rx_gain` | Gains in dB. | by model (30 dB on a B210) |
| `tx_amplitude` | Digital level, 0 to 1. | 1 |
| `tx_phase` | Static phase, degrees. | 0 |
| `rx_antenna`, `tx_antenna` | Ports. | `RX2`, `TX/RX` |

The [BVI Editor](../../apps/bvi-editor.md) shows every other setting (filters,
calibration pulses, DPIC tuning) with explanations. The full list is in the
[configuration reference](../../reference/configuration.md#usrp-block).

### Gain and frequency limits

The device panel only offers values the radio can reach:

| Family | Carrier | Rx gain | Tx gain | Max rate |
| --- | --- | --- | --- | --- |
| B2xx | 70 MHz – 6 GHz | 0 – 76 dB | 0 – 89.75 dB | 61.44 MS/s |
| N2xx, X3xx (UBX) | 10 MHz – 6 GHz | 0 – 31.5 dB | 0 – 31.5 dB | 25 / 200 MS/s |
| N300, N310 | 10 MHz – 6 GHz | 0 – 75 dB | 0 – 65 dB | 153.6 MS/s |
| N320, N321 | 3 MHz – 6 GHz | 0 – 60 dB | 0 – 60 dB | 250 MS/s |

N2xx, X3xx and N3xx radios cannot reach every sample rate exactly (3 MS/s
becomes 3.0303 MS/s on an N210). BioView uses the rate the radio reached and says
so when the group connects.

## Several radios in one group

List more than one radio under `hardware`. Their channels are numbered together in
the order listed: with two B210s using both channels, the first radio has Tx1–Tx2
and the second Tx3–Tx4. See the [4×4 MIMO example](../examples.md#44-mimo-with-two-b210s).

For measurements across two radios, use a common 10 MHz reference to limit relative frequency drift. A shared pulse per second (PPS) provides an edge for aligning their device time counters. Set `clock` and `pps` to match the references physically connected to the radios.

## What gets recorded

You can keep the live plots simple and still save what you'll need for analysis. By default, the server records amplitude and phase for each measurement pair, even if you only plot amplitude. Set `save_iq` if you want the in-phase and quadrature components of the demodulated signal. You can also set the saving and display rates separately.

--8<-- "includes/diagrams/cw-signal.html"

## Cancelling the direct path (DPIC)

When the transmitter's own leakage into the receiver swamps the signal you want,
a second transmitter can cancel it. Add a DPIC loop in the channel map and press
**Balance** in the device panel; see the
[DPIC example](../examples.md#direct-path-cancellation-dpic-on-one-b210) and
[how DPIC works](../../reference/dpic.md).

## Checking acquisition

If a radio fails to initialize, check its name in the Configurator on the acquisition computer. For gaps or discontinuities during a run, check the server log for receive overruns, queue drops or driver errors. See [Troubleshooting](../../home/troubleshooting.md#data-drops).
