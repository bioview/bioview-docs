# Channel addressing and MIMO

Multiple radios within a USRP group are represented as one **virtual device**.
Transmit (Tx) and receive (Rx) channels are assigned global indices, first by the
order of radios in `hardware` and then by each radio's local channel order. The
channel map refers to these global indices.

```json
"hardware": {
  "MyB210_4": { "tx_channels": [0, 1], "rx_channels": [0, 1], "...": "..." },
  "MyB210_7": { "tx_channels": [0],    "rx_channels": [0, 1], "...": "..." }
}
```

gives global Tx `0, 1` on `MyB210_4` and global Tx `2` on `MyB210_7`; global Rx
`0, 1` then `2, 3`. **Everything in `channel_map` is written in these global
indices.**

--8<-- "includes/diagrams/channel-map.html"

## Layouts

### `full_nxn` (default)

Every measurement Tx crossed with every measurement Rx. One source per pair,
labelled `Tx<i>Rx<j>` where `i` and `j` are 1-based *positions within the
measurement set*, not global indices — so labels stay stable and readable when
some global channels are reserved for injection.

### `hybrid_mimo`

Names the measurement channels explicitly, leaving the rest free for other
duties (typically DPIC injection):

```json
"channel_map": {
  "layout": "hybrid_mimo",
  "mimo": { "tx_global": [0, 1], "rx_global": [0, 1] },
  "dpic": [ { "inject_tx": 2, "measure_tx": 0, "measure_rx": 0 } ]
}
```

Here global Tx 2 radiates the cancellation copy and never appears as a source.

### `custom`

An explicit list of Tx/Rx pairs, each optionally named:

```json
"channel_map": {
  "layout": "custom",
  "pairs": [
    { "tx": 0, "rx": 0, "label": "Chest" },
    { "tx": 1, "rx": 2, "label": "Wrist" }
  ]
}
```

## Amplitude and phase

Every Tx/Rx pair is demodulated to a complex baseband, from which the pipeline
derives two real quantities: the normalized magnitude and the unwrapped angle
in radians with the static Tx phase removed. `components` chooses which of them
the group streams:

```json
"components": ["amplitude", "phase"]
```

Each pair then advertises **two** sources rather than one, adjacent in channel
order — `Tx1Rx1` and `Tx1Rx1_Phase`. The amplitude row keeps the bare label, so
a configuration that does not set `components` is unchanged: amplitude only,
same labels, same channel numbers.

Both rows are demodulated together from the same chunk, so the phase is exactly
the angle of the sample whose magnitude sits beside it — there is no second
pass and no chance of the two drifting apart.

!!! note "Streamed is not the same as recorded"

    `components` decides what is **streamed** and so what can be plotted;
    `display_sources` decides which streamed sources open a plot. The recording is
    written from the save stream, and with `save_both_components` (default true)
    an amplitude-only group still saves amplitude **and** phase for every pair, as
    paired records. Set `save_both_components: false` to record only the streamed
    rows. See [What is streamed and what is recorded](configuration.md#what-is-streamed-and-what-is-recorded).

Under `save_iq: true` the same two slots carry I and Q instead of magnitude and
angle; the `_Phase` label then names the quadrature row.

## Injection channels are not sources

Any Tx named as an `inject_tx` in `dpic` is excluded from the measurement set.
It radiates, but it produces no data source and no plot.

## Per-channel IF

`if_freq` is per Tx channel, in the device's local channel order. The receive
chain band-passes around each measurement Tx's IF (`if_filter_bw`), which is how
simultaneous Tx channels are separated at a shared receiver. It is also why a
DPIC inject Tx must sit on the *same* IF as the Tx it is cancelling — see
[DPIC](dpic.md).

## Calibration reference rows

While `calibration.record_reference` is true (the default), the backend advertises
an extra `CalRef_Tx<n>` source per Tx in `calibration.inject_channels` (default
`[0]`, so `CalRef_Tx1`), whether or not the calibration overlay is enabled. Those
rows go to the display as well as to disk, so the reference envelope can be
watched live. Set `record_reference` to false for a group that never calibrates.
