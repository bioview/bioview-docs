# DPIC: direct-path interference cancellation

Suppose the signal you're trying to measure is small, but the receiver also picks up a much stronger signal straight from the transmitter. That direct path can use up much of your receiver's useful range. Direct-path interference cancellation (DPIC) adds a second transmit signal and adjusts its phase and amplitude to reduce the part you don't want to measure.

## The model

--8<-- "includes/diagrams/dpic-model.html"

One Tx carries the measurement signal. Its direct path leaks into the Rx as a
complex term `d`. A second ("inject") Tx radiates a copy of the **same** IF tone
through a coupling `h`, scaled by a digital weight `w = a*exp(j*phi)`. The
residual at the receiver is

```
r(w) = d + h*w
```

For nonzero `d` and `h`, the residual magnitude is periodic in `phi` and has
a minimum at `angle(-d/h)` for positive amplitude. At that cancelling phase,
its dependence on amplitude is V-shaped. The search uses these relationships
to narrow a coarse bracket before taking finer measurements.

## The search

The search starts with coarse phase and amplitude steps, then measures around the best values with finer steps. We use the same four sweeps as the `Pig_2Ch_NCS_BIOPAC_BalanceSignal` LabVIEW VI.

--8<-- "includes/diagrams/dpic-search.html"



| # | Sweep | Range | Step | Points |
|---|-------|-------|------|--------|
| 1 | Coarse phase, at `coarse_probe_amplitude` (0.1) | 0..360 deg | 6 deg | 60 |
| 2 | Coarse amplitude, at the phase from 1 | 0..1 | 0.05 | 20 |
| 3 | Fine phase, around the phase from 1 | +/- 6 deg | 0.2 deg | 60 |
| 4 | Fine amplitude, around the amplitude from 2 | +/- 0.05 | 0.001 | 100 |

Each fine sweep spans +/- one coarse step around the coarse minimum, covering
the corresponding bracket. The selected point is the minimum among the values
measured during that sweep; it need not improve on the initial seed.

Each coarse point dwells for **200 ms**, each fine point for **100 ms**, and
applying a sweep's winner adds **500 ms**. These waits follow the wait for fresh
receiver chunks. They give the hardware time to settle and make progress
visible in the live plot.

Allow time for 241 measurements per pair in the default search, including the waits for fresh samples and the time for hardware to settle. Gain adjustment adds its own time. `time_budget_s` divides the search time among pairs on one radio. The shipped setting is 120 seconds (the balancer itself defaults to 300 seconds). If a sweep runs out of time, it keeps the best point it measured and logs a warning with the result marked `truncated`. [Radios are balanced together](#radios-are-balanced-together)

The VI's gain step ("tune Rx gain to a DC value of ~0.5", the
[gain stage](#gain-stage) below) runs on either side of the search: before,
because a null search is meaningless if the direct path sits in the noise
floor; and again after, because the null leaves the Rx far below its operating
point. `min_metric` is recorded before the second run, so the reported null
depth compares two measurements at one gain setting.

One deliberate departure from the VI: the VI waits a fixed 100-200 ms per point
for the Rx to catch up. Here every measurement instead blocks for chunks
captured *after* the change (see "Stale reads" below), so a measurement is not taken from a queued chunk captured under the old setting.

## Gain stage

Before and after the cancellation search, the balancer adjusts the measurement
level using the VI's procedure: **the measure Tx's analog gain and the
measure Rx's gain move together, 1 dB at a time**, with a 250 ms settle, until
the measured amplitude sits inside `amplitude_target ± amplitude_tolerance`. Raising Rx
gain alone would lift the noise floor with the signal; raising the measurement
Tx as well lifts the direct path that is about to be cancelled.

The VI's loop is unbounded. `max_gain_steps` bounds it here, and the ladder
also stops when both gains are already against the end of their range, so a
unreachable target, such as one caused by a disconnected antenna, produces a
failure rather than an indefinite gain-adjustment loop.

A backend with no analog gain control -- the simulator -- leaves the gain
accessors unset and the stage is skipped.

## Watching it run

If **Balance** reads *coarse phase 12/60*, you're looking at the current sweep and point. Each measurement reports the applied value, the metric and both gains. The server includes the latest report in `GET_DEVICE_STATUS`. The Monitor reflects it in the settings for injection phase and amplitude, measurement Tx gain and measurement Rx gain.

The panel updates these controls without issuing new parameter commands. This
prevents reflected progress values from competing with the balancer's own
updates.

## Running it

A balance can take a minute or more, so it runs asynchronously:

1. The backend starts a search thread while its command loop continues answering
   Stop and Shutdown.
2. The server acknowledges the request, then publishes progress and the result
   through `GET_DEVICE_STATUS`.
3. A client worker polls every 0.5 seconds and updates the panel through Qt signals.

Run one balance at a time. If you send a second request while the search is active, the backend refuses it.

You can stop a run while it's balancing. Stop, disconnect and shutdown all ask the balancer to abort. `DpicBalancer.should_abort` is checked at each sweep point, so the search can exit without waiting out its entire time budget.

Editing the channel map applies live, including the DPIC loop list: the
backend rebuilds its sources and pairs from the new map, so a loop added in the
settings panel is balanceable without re-initializing the device. The map is
frozen while streaming, since it decides how many rows the pipeline emits.

## Inject frequency

Balance retunes each pair's inject Tx onto its measure Tx's IF before the
search. The receive chain band-passes around the measure Tx's IF, so an
injection at any other frequency is rejected by that filter and cannot cancel
the direct path whatever weight the search picks. With `if_freq` of
`[100e3, 110e3]` and a pair injecting from Tx2 to measure Tx1, both run at
100 kHz for the balance and afterwards.

The change reaches the transmit workers, the processing worker's band-pass, and
the stored configuration together, so the settings panel shows the IF the radio
is actually driven at.

## Reporting

Every outcome carries a reason. `_run_dpic_balance` returns
`{"ok", "message", "results"}`; the IPC layer replies `ERROR` when `ok` is false,
and the server forwards the backend's message. No configured pairs or a missing
processing worker therefore produces an error rather than a successful balance.

Each sweep records a `DpicStage`: points planned, visited, and measured, plus
its winner and elapsed time. These are logged at debug level per pair, so a
short balance names the sweep that was cut short instead of just finishing
early. `truncated` is set when the time budget stopped a sweep mid-way; the
result is then the best point seen, not a completed search, and it is logged as
a warning.

The Rx-gain step runs *before* the deadline is set. It is a prerequisite of the
search rather than part of it, and on a slow measurement path it could
otherwise consume the whole budget and leave every sweep to break on its first
point.

## Retired channels

Adding a DPIC pair retires **both halves** of the inject channel: the Tx is
radiating the cancellation tone rather than a measurement signal, and the Rx
sharing that physical port has nothing to receive, so every `TxNRxM` row
against it is noise by construction. `resolve_channel_map` drops both, matching
the Rx on `(device, channel)` from the registry rather than on index, and the
Configurator's channel-map matrix resizes as pairs are added and removed.

`custom` layouts retain their explicitly listed pairs, since those entries
define the requested measurements directly.

## Same IF, always

**The inject Tx must be driven at the same IF as the measure Tx.** The receive
chain band-pass filters around the measure Tx's IF, so an inject Tx placed on a
different IF is rejected by that filter and can never cancel the direct path,
whatever weight the solver picks.

## Same clock, always

The inject Tx must also be locked to the measure Rx's clock, or its tone drifts
against the direct path and no fixed weight holds a null. Every Tx on the Rx's
own radio qualifies; a Tx on another radio qualifies only when both radios take
an external reference (`"clock": "external"`). The Configurator's inject list
offers only those Tx for the chosen measure Tx and Rx, and the server logs an
error for a loaded loop that breaks the rule.

## Stale reads

Change a transmitter's phase and the next buffer you read may still show the old value. Roughly 20 packets can be buffered before counting what BioView has queued. The balancer checks the measurement sequence and waits for one captured after the setting changed. Otherwise it could end up scoring the wrong phase.

The metric is always the normalized mean baseband magnitude. It must not be
derived from the first stored component: under `save_iq` that is `mean(Re{·})`,
a signed quantity whose minimum is the most negative excursion rather than a
null.

## Radios are balanced together

The loops on different radios are physically independent — separate Tx chains,
separate Rx chains — so `balance_all` groups them into one lane per radio,
runs the lanes concurrently, and runs each lane's loops in series. Two loops on
one radio still contend for its channels, so they stay in one lane. A lane
divides the budget between its own loops only, so a one-loop lane gets the
whole of it.

Which radio a loop belongs to is `DpicChannel.device`, taken from the inject
Tx: that is the channel the search actually drives.

Set `"parallel_devices": false` when radios share components, such as a local
oscillator or antenna, that prevent independent adjustment. Their loops then run
sequentially.

Results are re-ordered into the configuration's pair order on the way out,
whichever lane finished first, so the log, the report and the saved
`last_results` are unaffected by the timing.

## Configuration

```json
"channel_map": {
  "layout": "hybrid_mimo",
  "mimo": { "tx_global": [0, 1], "rx_global": [0, 1] },
  "dpic": [ { "inject_tx": 2, "measure_tx": 0, "measure_rx": 0 } ]
},
"dpic_balance": {
  "auto_on_start": false,
  "amplitude_target": 0.5,
  "settle_time_s": 0.02,
  "time_budget_s": 120.0,
  "coarse_phase_step_deg": 6.0,
  "coarse_amplitude_step": 0.05,
  "coarse_probe_amplitude": 0.1,
  "phase_step_deg": 0.2,
  "amplitude_step": 0.001,
  "parallel_devices": true
}
```

Indices are **global** Tx/Rx indices across the whole virtual device group.
`measure_rx` is a *receive* index and must be given explicitly unless it happens
to equal `measure_tx`, which is only true for a 1x1 layout.

A balance can be triggered from the Monitor at any time, or run automatically at
Start with `auto_on_start`. An auto balance runs *after* `START_STREAMING` has
been answered — it can take a minute or more, and must never hold up the reply.
