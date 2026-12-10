# BIOPAC units

BioView supports acquisition from BIOPAC **MP36 / MP36R**, **MP150** and **MP160**
units. The enabled analog inputs may contain ECG, EMG, respiration, EDA or other
physiological signals.

!!! warning "Windows only, with BIOPAC's Hardware API"
    BIOPAC units are driven by BIOPAC's Hardware API (BHAPI), which you buy from
    BIOPAC Systems Inc. and install separately; BioView cannot include it. BHAPI is
    Windows-only, so BIOPAC recording is too. The rest of a session (radios,
    microphones) works on any system.

The MP36 is confirmed to work. The MP150 and MP160 settings follow BIOPAC's
documentation but have not yet been tried on a unit; BioView logs a warning when
one connects. If yours does not connect, see [Device codes](#device-codes).

## Setting up

1. Install the BIOPAC Hardware API.
2. Make sure `mpdev.dll` can be found: in the BioView folder, on `PATH`, or named
   with `mpdev_path` in the `.bvi`.
3. If the DLL or driver will not load, check the reported cause before changing
   Windows settings. See [Troubleshooting](../../home/troubleshooting.md#biopac-device-fails-to-initialize).
4. Connect the MP36 by USB, or the MP150/MP160 by Ethernet.

## A configuration

```json
"BIOPAC": {
    "type": "BIOPAC",
    "model": "MP36",
    "sample_rate": 1000,
    "channels": [1, 1, 0, 0],
    "labels": ["ECG", "Resp"]
}
```

| Setting | What it does | Default |
| --- | --- | --- |
| `model` | `MP36`, `MP150` or `MP160`. | `MP36` |
| `sample_rate` | Acquisition rate in samples per second. The save rate also depends on `save_downsample_factor`. | 1000 |
| `channels` | One entry per analog input: `1` to record it, `0` to skip it. | `[1, 1, 1, 1]` |
| `labels` | Names for the recorded inputs, in order. | `Ch1`, `Ch2`, … |
| `port` | `"auto"`, a COM port such as `"COM3"`, or the unit's IP address. | `"auto"` |
| `mpdev_path` | Where `mpdev.dll` is, if Windows cannot find it. | — |
| `connection_type` | `10` USB or `11` Ethernet. | the model's own |
| `save_downsample_factor` | The recording is `sample_rate ÷ this`. | 1 |
| `latency_s` | Seconds to take off every timestamp, if you have [measured the delay](#timing). | 0 |

Only inputs set to `1` produce sources: with `[1, 1, 0, 0]` and the labels above
you get `BIOPAC: ECG` and `BIOPAC: Resp`. Inputs can also be switched on and off
in the Monitor's BIOPAC panel.

One BioView server drives one BIOPAC unit.

## Timing

BioView times BIOPAC samples by the unit's own sample clock, lined up with the
computer's clock from the reads that reach it soonest, so a busy computer does
not shift them. Any fixed delay inside the unit and driver is not seen. To measure it, record a pulse train that
reaches a BIOPAC input and another device at the same moment, then run:

```bash
python tools/edge_lag.py session.bvr "RF: Tx1Rx1" "BIOPAC: Ch1"
```

from the BioView source folder. Put the delay it reports in `latency_s`.

## Device codes

If an MP150 or MP160 does not connect, set `device_code` and `connection_type`
from the `MPTYPE` and `MPCOMTYPE` values in BIOPAC's `mpdev.h`, and please
[report](../../contributing/reporting.md) the values that worked.

## If the plot scrolls slowly

The plot's time axis assumes the configured rate, so a trace that scrolls at half
speed means samples arrive at half the rate. With BIOPAC this happens when the
driver cannot use its buffered mode and BioView falls back to reading one sample
at a time; BioView warns when it does. Lower the sample rate, or check the
Hardware API version.
