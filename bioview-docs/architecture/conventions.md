# Naming, units and source identity

A key like `time_budget_s` tells you what the setting means and what unit to use. Keep that name consistent in the study file, Editor and backend.

## Configuration keys

| Pattern | Meaning | Examples |
| --- | --- | --- |
| `snake_case` | Every key. | `save_dir`, `carrier_freq` |
| `UPPERCASE` | The `type` value of a block. | `"EXPERIMENT"`, `"USRP"`, `"BIOPAC"`, `"MICROPHONE"` |
| `…_s`, `…_hz`, `…_deg`, `…_db`, `…_us` | Unit suffix: seconds, hertz, degrees, decibels, microseconds. | `time_budget_s`, `chirp_start_hz`, `phase_step_deg`, `gain_step_db` |
| `tx_…`, `rx_…` | Per transmit / receive channel. | `tx_gain`, `rx_antenna` |
| `…_channels` | Lists of **local** channel numbers on one radio, 0-based. | `tx_channels: [0, 1]` |
| `…_global`, `inject_tx`, `measure_tx`, `measure_rx` | **Global** channel numbers across a USRP group, 0-based. | `mimo.tx_global` |
| `…_downsample_factor` | An integer divisor of a rate. | `save_downsample_factor` |
| `auto_…`, `enable_…`, `record_…`, `save_…` (booleans) | Something BioView does when true. | `auto_on_start`, `enable_save`, `save_iq` |

Keys predating the unit-suffix rule carry their unit in the documentation instead:
`sample_rate`, `carrier_freq`, `if_freq`, `if_filter_bw` (Hz) and `tx_gain`,
`rx_gain` (dB).

Declare each key in `KNOWN_KEYS` for validation and in the [.bvi schema](../reference/bvi-schema.md) for its kind, default and help. The schema test checks that they agree. When renaming a pre-release key, update the class, schema, labels, examples and docs together. Display labels live in `datatypes/configuration/labels.py`.

## Device groups, sources and channels

| Name | Form | Notes |
| --- | --- | --- |
| Group id | The block's key in the `.bvi`. | User-chosen (`RF`, `BIOPAC`). Prefixes every source and log line. |
| Source name | `"<group_id>: <label>"` | What the UI and `display_sources` show: `RF: Tx1Rx1`. |
| `DataSource` identity | `(group_id, channel)` | `label` is excluded from equality and hashing, so it can change freely. |
| USRP pair label | `Tx<i>Rx<j>` | `i`, `j` are **1-based positions within the measurement set**, not global indices, after excluding reserved channels from automatic measurement layouts. |
| Phase / Q row | `<pair>_Phase` | The second component of a pair, adjacent to it by channel. |
| Calibration reference | `CalRef_Tx<n>` | One per injecting Tx (1-based global Tx) when `record_reference` is set. |
| BIOPAC label | `Ch<n>` | 1-based over **enabled** channels, unless `labels` is given. |
| Microphone label | `Audio`, or `Audio<n>` | `Audio1`… when there is more than one channel. |
| USRP name | `uhd.find` name, or an alias | Unnamed radios become `<product>_<serial>`. |

On a single USRP with the first transmitter and receiver enabled, configure the pair as `0, 0` and look for `Tx1Rx1` in the Monitor.

## Files

| File | Name |
| --- | --- |
| Recording | `<file_name>.bvr`; a routine adds `_<label>`; an existing name gets `_2`, `_3` … |
| Processed recording | `<name>_Processed.bvr` beside the original (`formats.processed_path_for`). |
| Configuration backup | `<name>.bvi.bak`, written before every save from the Monitor or the BVI Editor. |
| Per-user state | `~/.bioview/` holds `log-settings.json`, `usrp_serial_numbers`, `usrp_device_aliases` and `mpdev_path`. Run logs are in `logs/` by default and can be moved to a different folder for future runs. |

## Recording format fields

`.bvr` header and trailer keys follow the configuration rules, with absolute times
suffixed by their epoch and offsets by their unit: `t0_unix`, `t0_utc`,
`t_offset_us`, `t_end_offset_us`, `first_sample_unix`. `fs` is a save rate in Hz.
See [the .bvr format](../reference/bvr-format.md).

## Code

| Kind | Convention | Examples |
| --- | --- | --- |
| Backends | `<Device>Backend`, subclass of `Backend` or `InstrumentBackend`. | `USRPBackend`, `BIOPACBackend` |
| Acquisition threads | `<Thing>Worker`, subclass of `PausableWorker`; the one that reads the device subclasses `AcquisitionWorker`. | `ReceiveWorker`, `ProcessWorker`, `MicrophoneAcquisitionWorker` |
| Configuration classes | `<Device>Configuration`, with `BASE_<DEVICE>_CONFIG` holding the defaults. | `USRPConfiguration`, `BASE_USRP_CONFIG` |
| Widgets | `…Panel` for a strip card, `…Dialog` for a modal, `…Grid` for plots. | `USRPSettingsPanel`, `StatisticsDialog`, `PlotGrid` |
| Constants | `UPPER_CASE` in `bioview.constants`; timeouts in seconds as `…_TIMEOUT`, queue depths in chunks as `…_QUEUE_DEPTH`. | `INIT_TIMEOUT_USRP`, `SAVE_QUEUE_DEPTH` |
| Wire enums | `Command`, `Response`, `BackendCommand`. TCP control messages carry enum names. Backend queues carry Python objects. | `START_STREAMING` |
| App roles | `--role` values, lower-case and hyphenated. | `monitor`, `server-app`, `editor` |
| Desktop ids | `org.bioview.BioView[.<App>]` (`assets.DESKTOP_NAMES`). | `org.bioview.BioView.Editor` |
| Console scripts | `bioview[-<app>]`. | `bioview-viewer`, `bioview-editor` |
| Styling | Use the shared palette, type scale and control sizes in `ui.tokens`. Apply widget variants through `ui.style` and plot colors through `ui.plot_style`. | `set_variant(start, "primary")`, `series_color(i)` |
| Icons | [Solar](https://www.figma.com/community/file/1166831539721848736) Bold Duotone icons by 480 Design (CC BY 4.0), by plain name, set with `ui.chrome.set_icon`, which draws them in the interface ink (or the accent with `accent=True`); icons on a primary or danger button take the on-accent ink. Icons carry no status colour: status is shown with a word and a token-coloured mark. Only icons in use are vendored, in `assets/icons/` (licences beside them); a missing name raises at startup. | `"save"`, `"play"` |

### Type annotations

Annotate parameters, returns, and class and module attributes. This also applies to helpers, callbacks and test fixtures. Leave `self`, `cls` and inferred locals as they are. Use explicit unions for optional values, `TypedDict` for structured payloads, and `Any` at dynamic boundaries such as native drivers. Runtime validation still belongs at the boundary.

### Exception handling

Catch and report the errors a driver or I/O call documents. Use context managers or `finally` for cleanup and let programming errors surface. For a shared queue, handle a full or empty result at the operation itself. Another consumer can change the queue after a separate check.

### Comments and docstrings

* A docstring is one line saying what the thing is or returns.
* Comments are at most two lines, and only for what the code cannot say: why a
  lock is not taken, why a copy is unconditional, why a bound exists.
* No history in code ("used to", "the old version"). Design rationale and history
  belong on this site.

### Behaviour shared by backends

The base `Backend` implements shared behavior, including status reporting,
logging, lifecycle messages, save/display workers and bounded queues. Subclasses
provide device-specific initialization, source definitions and the status
description returned by `describe()`. See [Adding a device backend](backend/adding-a-backend.md).

### Tests

* A test's name states the rule it checks: `test_reset_prunes_empty_blocks`.
* Hardware is faked at the driver boundary (`tests/server/fakes`: `uhd`, `mpdev`,
  `sounddevice`), so real backends run unchanged.
* Prefer one parametrized test over several near-copies; no tests for bugs a
  restructure has made impossible; no wall-clock benchmarks in the suite.
