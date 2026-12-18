# Ettus USRP

Universal Software Radio Peripheral (USRP) devices are convenient for using software-defined radio and help provide quick prototyping for any study that uses RF sensing. Since USRP radios may be configured to work in a multiple-input-multiple-output (MIMO) configuration, the smallest unit for these devices is a group where you describe the physical radios belonging to it. These may be arranged in a bunch of configurations including MIMO with/without direct-path interference cancellation, calibration injection, and so on.

## Supported Devices

* B200, B210, B200mini, B205mini (USB)
* N200, N210, X300, N300, N310, N320, N321 (Ethernet)
* X310 (Ethernet)

!!! info "Requirements"
      The only thing required is the ```uhd``` driver and Ettus USB drivers.

## Networked radios

If your Ethernet radio doesn't show up, check the address of the network adapter that's actually cabled to it. The computer and radio need to be on the same subnet.

1. Find the radio's address. Factory defaults are `192.168.10.2` (N2xx, X3xx 1 GbE, N3xx SFP0), `192.168.40.2` (X3xx 10 GbE) and `192.168.20.2` (N3xx SFP1).
2. Give the network adapter cabled to the radio a fixed address on the same network, such as `192.168.10.1`, mask `255.255.255.0`, no gateway.
3. On a 10 GbE link, enable jumbo frames (MTU 9000) on that adapter.
4. On Windows, mark that network as **Private**; on any system, allow UDP to and from the radio through the firewall.
5. On Linux, raise the network buffers once per boot:
   `sudo sysctl -w net.core.rmem_max=33554432 net.core.wmem_max=33554432`.

## Firmware and FPGA images

If UHD reports a version mismatch on an N2xx or X3xx, run the commands shown in the error. From an Ettus installation matching BioView's UHD version, download the images with `uhd_images_downloader -t usrp2` or `-t x3xx`, then use the provided `uhd_image_loader` command and power-cycle the radio. For an N3xx, follow Ettus' update instructions for the device.

## Usage Example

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

This makes four radar sources, `Tx1Rx1`, `Tx2Rx1`, `Tx1Rx2` and `Tx2Rx2`, plus `CalRef_Tx1`, the calibration reference for transmitter 1. The reference is streamed and recorded unless you set `"calibration": {"record_reference": false}`.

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
| `channel_map` | Which pairs are measured. See [Channel addressing and MIMO](../../architecture/backend/usrp.md#channel-addressing-and-mimo). | every Tx with every Rx |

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

The [BVI Editor](../apps/bvi-editor.md) shows every other setting (filters,
calibration pulses, DPIC tuning) with explanations. The full list is in the
[configuration reference](../../protocol/experiment-schema.md#key-reference-usrp).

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

For MIMO, simply list more than one USRP under `hardware`. Their channels are numbered together in the order listed: for example, with two B210s using both channels, the first radio has Tx1–Tx2 and the second Tx3–Tx4. See the [4×4 MIMO example](../guide/examples.md#44-mimo-with-two-b210s). Practically, for measurements across two radios, use a common 10 MHz reference to limit relative frequency drift. A shared pulse per second (PPS) provides an edge for aligning their device time counters. Set `clock` and `pps` to match the references physically connected to the radios.