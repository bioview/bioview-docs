# Experiment Schema

If you add a setting to a `.bvi`, the Editor needs to know what control to show, what value to use by default and which values to accept. Define those in `datatypes/configuration/schema.py`. The same schema drives validation and the [settings tables](#key-reference).

## The schema

--8<-- "includes/diagrams/schema.html"

| Field | What it controls |
| --- | --- |
| `Setting.path` | Where to write the value. For example, `calibration.enabled` lives under `calibration`. |
| `kind` | How the form parses the value, such as a number, duration, file path or list of a given element type. |
| `minimum`, `maximum`, `exclusive_minimum` | Bounds for numbers, including each number in a list. |
| `broadcast` | Lets a per-channel setting accept one value for every channel. The Editor saves that as a scalar. |
| `default` | The value the form displays when a key is absent. `_from()` reads it from `BASE_<TYPE>_CONFIG` when the configuration class owns it. |
| `Collection` | A named dict such as `hardware`, or a list such as `routines`. **Add item** inserts the collection's template. |
| `internal_keys`, `entry_keys_at_block` | Keys recognized outside the main form. The former covers internal values such as `save_label`. The latter allows radio settings at group level. |

`schema_for(block)` selects a `BlockSchema` by `type`. Form labels come from `datatypes.configuration.labels`, shared by the Editor and the Monitor.

### Keeping the schema consistent

`tests/core/test_config_schema.py` checks the schema against each class's `KNOWN_KEYS` in both directions. It also parses block templates and validates defaults. When adding a key, check its kind, default, bounds and help text alongside the configuration class.

## The editor

--8<-- "includes/diagrams/editor.html"

Open a file and the Editor works on its JSON dictionary. If a key is missing, the form shows its default without writing it to the file. Editing sets the key. Resetting the field removes it and prunes empty parent objects. An unknown key is displayed read-only with a remove button, so opening and saving a file preserves it unless you remove it.

### Validation

1. **While typing**, `SettingValidator` rejects text of the wrong kind. An incomplete number or one outside the valid range can remain in the field while you edit it.
2. **On commit**, `parse_setting` parses the value and checks `Setting.problem()` before `set_path` writes it.
3. **For the whole study**, `validation.problems()` checks the block types, unknown keys, ranges and combinations. Examples include two Experiment blocks, a per-channel gain list of the wrong length, a BIOPAC label count that differs from its enabled inputs, and a USRP group without radios. The Editor shows these in **Checks**.

### Relationship to the Monitor's Configure dialog

The Monitor's `ConfigurationEditor` subclasses `BviEditor` and adds **Apply**. It compares the edited settings against the session, applies what it can (such as a display change) and lists what needs the configuration to be reloaded (such as a new device group). Both apps use `dumps_bvi` when writing the file.


## Key Reference

Select the type of block you're editing. Dotted keys belong inside a nested object. For example, `calibration.enabled` goes under `"calibration": {"enabled": …}`.

--8<-- "includes/key-reference.txt"
