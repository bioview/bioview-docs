# BVI Editor

![](/assets/editor-showcase.svg)

Use the BVI Editor to prepare a study before connecting the instruments. Each device group has a form with the available settings, their defaults and accepted values. The Editor saves the result as a JSON `.bvi` file.

Start it from **BioView BVI Editor** in your app list, with **Edit Experiment Spec**
on a `.bvi` file's right-click menu (Windows, if chosen during installation; on
Windows 11 it is under **Show more options**), or from a terminal:

```bash
bioview-editor study.bvi
```

## The window

* **Outline** (left): the blocks in the file, each with its kind. Device groups
  show their lists underneath with how many entries each has: a USRP group's
  **Radios**, **DPIC loops** and **Custom pairs**; the Experiment's **Routines**.
  A block with a problem has a warning mark.
* **Settings** (middle): every setting of what is selected, one card per section,
  with each field's name, purpose and accepted values displayed together. The choices above the cards show every section
  (**All**) or just one.
* **Checks** (right): **Looks good**, or configuration problems to fix before acquisition,
  such as a misspelled setting, a value of the wrong kind in a manually edited file, a
  radio with three gains for two channels, or a USRP group with no radios. Click a
  problem to go to its block. Below that, how many blocks, radios, routines and
  DPIC loops the file has. **JSON** in the toolbar shows the file as it will be
  written instead.

## Building a configuration

1. **New** starts a file with an Experiment block.
2. **Add block** adds a USRP group, a BIOPAC unit or a microphone. A new USRP
   group asks for the name of its first radio immediately.
3. Select a list in the outline (Radios, Routines, …) and press **Add item**
   (it reads **Add radio**, **Add routine** and so on) to add a radio, routine,
   DPIC loop or custom pair.
4. Fill in the settings. **Rename** (F2) renames a block or a radio; **Remove**
   deletes the selected block or entry.
5. **Save** writes the file. The previous version is kept beside it as
   `study.bvi.bak`.

## How settings are shown

* **Set** beside a name means the setting is written in the file. Without it, the
  setting is not, and the default shown in grey applies.
* The **↻** button beside **Set** removes the setting from the file, so the
  default applies again. Clearing a text box does the same.
* On/off settings are switches, labelled **On** or **Off**.
* Lists, such as per-channel gains, are typed comma-separated: `40, 40`. For
  gains, levels, phases and the filter width, a single number applies to every
  channel.
* Durations can be typed as `90`, `90s`, `3m` or `2:30`.
* Hover a setting's name to see the key it is written as in the file.

## What you can type

Each input is validated against the setting's declared type and range:

* **Number fields refuse letters.** You cannot type `fast` into a sample rate, or a
  minus sign where only positive values make sense.
* **Values outside the allowed range are outlined in red** as you type, with the
  reason shown at the bottom of the window ("Tx level should be between 0 and 1").
  They are not saved until they are corrected. Each setting's description ends with
  its allowed range.
* **Choices are drop-down lists**, so only valid options can be picked.
* **A file edited manually** may still contain a wrong value. The field shows it
  outlined in red, and **Checks** names it.

## Settings the editor does not know

If a file holds keys BioView does not read (a typo, or a key from an older
version), the editor keeps them as written and lists them under **Settings BioView
does not recognize**, each with a button to remove it. They are also listed under
**Checks**.

A file with invalid JSON syntax, such as a missing comma or bracket, cannot be
represented as a form. The Editor reports the affected line. Correct the syntax
in a text editor before reopening the file.

## BVI Editor or Configure?

Both interfaces edit `.bvi` configurations. The **BVI Editor** is intended for
study preparation and exposes every schema-defined setting without requiring
connected hardware. The Monitor's **Configure** dialog edits the loaded session
configuration and can apply supported changes to the running devices.
