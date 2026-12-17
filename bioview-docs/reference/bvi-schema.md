# Configuration schema and validation

When you add a setting, the Editor needs to know what control to put on screen, what value to show by default and what it will accept. Put those details in `bioview.datatypes.configuration.schema`. The Editor and the generated configuration reference both read this schema, so the new setting can show up in both.

## The schema

--8<-- "includes/diagrams/schema.html"

* **`Setting.path`** is dotted for nested keys: `calibration.enabled` lives at
  `block["calibration"]["enabled"]`. `key` and `parent` are derived from it and
  feed `datatypes.configuration.labels.label_for`, so labels are shared with the Monitor's
  Configure dialog.
* **`kind`** is one of `bool`, `int`, `float`, `text`, `choice`, `list` (with
  `element`), `duration` (`90`, `"3m"`, `"2:30"`), `number_or_text` (audio input
  names or indices), `folder`, `file`. It decides the widget and how typed text is
  parsed back (`ui.bvi_form.parse_setting`).
* **`minimum` / `maximum`** bound a number, or every number in a list;
  `exclusive_minimum` makes the lower bound strict ("more than 0").
  `range_text()` words the range for the form's help line and for messages.
* **`broadcast`** marks a per-channel list that also takes one number for every
  channel (gains, levels, phases, filter width); a single typed value is saved as a
  plain number, which the USRP backend broadcasts, rather than as a one-item list
  the backend would refuse for a multi-channel radio.
* **`default`** is read from `BASE_<TYPE>_CONFIG` through `_from()` wherever the
  configuration class has one, so the schema cannot drift from what the backend
  applies. Defaults owned elsewhere (USRP family values, `DpicBalancer` fields,
  the backend's `save_both_components`) are restated with the owner named in the
  help text, or left `None` with `nullable=True`.
* **A `Collection`** is a list of entries under one key: `named=True` for a dict
  (`hardware`: radio name → settings), `named=False` for a list (`routines`,
  `channel_map.dpic`, `channel_map.pairs`). Its `template` is what **Add item**
  inserts.
* **`internal_keys`** are read by the class but set by BioView, not manually
  (`save_label`, `record_duration_s`), or refused (`cdma`). They are excluded from
  the form without being reported as unknown.
* **`entry_keys_at_block`** are collection-entry keys a block may also carry once
  for every entry: on a USRP group, every radio key plus `if_filter_bw`.

`schema_for(block)` returns the `BlockSchema` for a block by its `type`, and
`BLOCKS` maps every type to its schema.

### Keeping the schema consistent

`tests/core/test_config_schema.py` checks, for every block type:

1. a block holding every schema setting (and one entry per collection) has no
   unknown keys according to the configuration class;
2. every key in the class's `KNOWN_KEYS` is a schema setting, a collection, an
   internal key or an entry key;
3. the block template parses cleanly;
4. every default passes its own setting's checks, so a range cannot contradict
   the value BioView applies.

If you add a key to a configuration class and the schema test fails, check that the new setting also has a kind, default and help text here. Those are what let it appear in the Editor and the reference. [Generated settings reference](configuration.md#every-key)

## The editor

--8<-- "includes/diagrams/editor.html"

* The editor holds the file as a dictionary and edits it in place. Unknown
  JSON values are retained. Saving normalizes formatting through `dumps_bvi`,
  the same writer the Monitor uses.
* **Unset is a state, not a value.** A row whose key is absent shows the default as
  placeholder text (or as the checkbox / combo state); editing it writes the key;
  the reset button or an emptied text box removes it with `del_path`, which also
  prunes nested objects left empty. Saved files therefore contain only what the
  author chose.
* **Unknown keys**: `ui.bvi_form.unknown_keys` lists top-level keys of an entry that
  no setting, collection, internal or entry key accounts for; the form shows them
  read-only with a remove button.

### Validation

Here's what happens as you type a value, leave the field and check the whole study. The same schema drives each check.

1. **Keystrokes.** Each text field carries a `SettingValidator` (`QValidator`). Text
   that cannot become a value of the setting's kind is `Invalid` and never appears
   (letters in a number, a minus sign where the minimum is non-negative, `3x` as a
   duration). Text that could still become one (`1e`, an out-of-range number) is
   `Intermediate`: Qt does not emit `editingFinished` for it, so it is never
   committed, and the row outlines it in red and reports
   `Setting.problem()`'s sentence on the window's status line.
2. **Commit.** `parse_setting` parses the text and runs `Setting.problem()` again
   before `set_path` writes anything.
3. **Whole file.** `datatypes.configuration.validation.problems(config)` reports, in the **Checks** list:
   the configuration class's `unknown_keys` (nested and per-radio typos), every
   value `schema.value_problems()` rejects (wrong types or ranges in a manually edited
   file, which the form also outlines when shown), per-channel lists whose length
   differs from the radio's channel count, BIOPAC label counts that differ from the
   enabled inputs, unknown block types, duplicate experiment blocks and USRP groups
   without radios.

### Relationship to the Monitor's Configure dialog

The Monitor's `ui.config_editor.ConfigurationEditor` subclasses `BviEditor`. It uses the same form and validation rules and adds an **Apply** action. The dialog compares the edited file with the session configuration, sends supported changes to the Monitor and lists changes deferred until the configuration is reloaded. For example, changing the display duration updates the plots, while adding a device group changes the setup for the next session.

## Wiring

| Piece | Where |
| --- | --- |
| Role | `launcher.CLIENT_ROLES` (`editor`), `run_client`; needs no server. |
| Console script | `bioview-editor = "bioview.launcher:main_editor"` in `pyproject.toml`. |
| Import layer | Beside the other apps in the import-linter `layers` contract. |
| Desktop id | `assets.DESKTOP_NAMES["editor"] = "org.bioview.BioView.Editor"`. |
| Installers | `installer/build.toml` `[[roles]]` (macOS launcher apps are generated from it); Windows Start-menu shortcut and the `.bvi` **Edit** verb in `setup.iss`; Flatpak `org.bioview.BioView.Editor.desktop` with `MimeType=application/x-bvi`, and the `application/x-bvi` type in `org.bioview.BioView.mime.xml`. |
