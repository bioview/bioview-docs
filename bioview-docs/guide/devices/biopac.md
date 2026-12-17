# BIOPAC units

To record physiology alongside your other signals, add a BIOPAC group and choose the analog inputs you wired up. BioView supports **MP36 / MP36R**, **MP150** and **MP160** units. The configuration names what each input measures, so you can tell `ECG` from `Resp` when the run is open in the Viewer.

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

In the example, `[1, 1, 0, 0]` enables the first two inputs, so the labels produce `BIOPAC: ECG` and `BIOPAC: Resp`. Match the labels to the enabled inputs in order. You can switch an input on or off in the Monitor's BIOPAC panel as well.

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

If the trace crawls even though you're still getting a signal, check for a warning about per-sample reads. When the driver can't use buffered acquisition, BioView reads one sample at a time, which can fall behind the configured rate. Try lowering the rate or checking the Hardware API version.
