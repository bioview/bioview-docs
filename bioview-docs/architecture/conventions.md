# Naming, units and source identity

When a setting travels from a study file to a device panel and on into the recording, you should be able to recognize it along the way. Use names that tell you what a value means and give its unit where applicable. For example, `time_budget_s` tells you there's a time limit and that it's in seconds.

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

Each configuration key has two complementary declarations, with consistency
enforced by an automated test:

* the configuration class's `KNOWN_KEYS` (`datatypes/configuration/*.py`), which
  identifies unrecognized keys during validation;
* the [.bvi schema](../reference/bvi-schema.md) (`datatypes/configuration/schema.py`),
  which gives the key its kind, default and help text for the BVI Editor.

`tests/core/test_config_schema.py` fails when a key is in one and not the other.
Human-readable labels for keys live in `datatypes/configuration/labels.py`; a key without an
entry is prettified from its name (`chirp_start_hz` → "Chirp start (Hz)").

Pre-beta, renaming a key needs no compatibility shim: rename it everywhere,
including the schema, the labels, the example files in the docs and this site.

## Device groups, sources and channels

| Name | Form | Notes |
| --- | --- | --- |
| Group id | The block's key in the `.bvi`. | User-chosen (`RF`, `BIOPAC`). Prefixes every source and log line. |
| Source name | `"<group_id>: <label>"` | What the UI and `display_sources` show: `RF: Tx1Rx1`. |
| `DataSource` identity | `(group_id, channel)` | `label` is excluded from equality and hashing, so it can change freely. |
| USRP pair label | `Tx<i>Rx<j>` | `i`, `j` are **1-based positions within the measurement set**, not global indices, so labels stay stable when channels are reserved for DPIC injection. |
| Phase / Q row | `<pair>_Phase` | The second component of a pair, adjacent to it by channel. |
| Calibration reference | `CalRef_Tx<n>` | One per injecting Tx (1-based global Tx) when `record_reference` is set. |
| BIOPAC label | `Ch<n>` | 1-based over **enabled** channels, unless `labels` is given. |
| Microphone label | `Audio`, or `Audio<n>` | `Audio1`… when there is more than one channel. |
| USRP name | `uhd.find` name, or an alias | Unnamed radios become `<product>_<serial>`. |

When you write the configuration, channel indices start at 0. Labels in the Monitor start at 1. For a single USRP with its first transmitter and receiver enabled, that's a configured pair of `0, 0` and a plot named `Tx1Rx1`.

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

Annotate every function's parameters and return value, including private helpers,
callbacks and test fixtures. `self` and `cls` need no redundant annotations.
Annotate class and module attributes; ordinary local variables may use inference.
Use `None` for functions without a return value and explicit unions for optional
values. Preserve the full set of inputs the implementation accepts.

Prefer concrete types, `Self`, generics, protocols for structural interfaces, and
`TypedDict` for structured payloads. Keep `Any` at genuinely dynamic boundaries
such as open-ended configuration values and native driver interfaces. Annotations
support static checking; they do not validate values at runtime.

### Exception handling

When a driver or I/O call fails, handle the error that call documents and report it before falling back. Use ownership checks, context managers and `finally` so a reviewer can see what gets released. Leave programming errors visible. A queue can change between checking it and using it (another consumer might beat you to it), so handle the specific race at the operation itself.

The [cleanup review](cleanup-review.md) records the decision for every audited
suppression block, the two remaining race cases, and the processing simplification.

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
description returned by `describe()`. See [Adding a device backend](adding-a-backend.md).

### Tests

* A test's name states the rule it checks: `test_reset_prunes_empty_blocks`.
* Hardware is faked at the driver boundary (`tests/server/fakes`: `uhd`, `mpdev`,
  `sounddevice`), so real backends run unchanged.
* Prefer one parametrized test over several near-copies; no tests for bugs a
  restructure has made impossible; no wall-clock benchmarks in the suite.
