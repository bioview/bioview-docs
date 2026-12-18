# Naming, units and source identity

![](https://www.explainxkcd.com/w/images/0/0a/documents.png)

Naming conventions are a dime a dozen. Here are some of ours to keep things a bit sane :)

## Code Conventions

- **Use `snake_case`** for functions, variables, and configuration keys.
- **Use `UPPER_CASE`** for constants and configuration block types, such as `EXPERIMENT`.
- **Put units in the name** when a value has one. Use suffixes like `_s`, `_hz`, `_deg`, `_db`, or `_us`.
- **Name things for what they hold or do.** Use `recording_path` if the value is a path to the recording.

| What you're naming | Convention |
| --- | --- |
| Device backend | `<Device>Backend`, derived from `Backend` or `InstrumentBackend`. |
| Worker thread | `<Task>Worker`. Use `AcquisitionWorker` for a worker that reads device samples. |
| Configuration class | `<Device>Configuration`, with defaults in `BASE_<DEVICE>_CONFIG`. |
| Widget | `<Purpose>Panel`, `<Purpose>Dialog`, or `<Purpose>Grid`, such as `StatisticsDialog`. |

- **Type annotations.** Annotate parameters, return values, and class and module attributes, including in helpers and tests. Let local variables use inference. Use `TypedDict` for structured payloads and reserve `Any` for genuinely dynamic boundaries.
- **Exception handling.** Catch and report the errors a driver or I/O operation documents. Use a context manager or `finally` for cleanup and let programming errors surface. With a shared queue, handle full or empty at the operation itself because the queue can change after a separate check.
- **Comments and docstrings.** Keep docstrings to one line. Use at most two lines for a comment, and give the reason the code can't show (for example, why a timeout exists). Put design history in the docs.
- **Shared behavior.** Keep common lifecycle, logging, status, and queue handling in the base backend. Put driver calls and channel definitions in the device subclass.

## Validation rules

- Declare a new key in the configuration class's `KNOWN_KEYS`, add its default to `BASE_<DEVICE>_CONFIG` where applicable, and describe its kind, default, constraints, and help in the [Experiment Schema](experiment-schema.md).
- Add a display label in `datatypes/configuration/labels.py` if the generated label is unclear. When renaming a key, update the class, schema, labels, examples, and docs together.
- Run `tests/core/test_config_schema.py` to check that the class and schema agree and that defaults and templates validate.

## Device groups

- The block's name in your `.bvi` is the **group ID**. Choose one you'll recognize in the plots and logs.
- The Monitor and `display_sources` use `<group_id>: <label>`. For example, a group named `Vitals` can expose a source called `Vitals: Respiration`.
- BioView identifies a `DataSource` by `(group_id, channel)`. A label can change without changing that identity.

## Files

- **Recordings** use `<file_name>.bvr`. A routine adds its label to the name. If that file exists, BioView adds `_2`, `_3`, and so on.
- **Processed recordings** use `<name>_Processed.bvr` beside the original.
- **Study backups** use `<name>.bvi.bak` when the Editor or Monitor overwrites an existing configuration.
- **Per-user settings and logs** live in `~/.bioview/` by default. The log location can be changed in Bug Reporter.

## Tests

- Name the behavior you expect, such as `test_reset_prunes_empty_blocks`.
- Fake hardware at the driver boundary so the real backend runs in the test.
- Parametrize cases that exercise the same rule. Use deterministic checks for behavior and keep wall-clock benchmarks out of the suite.
