# BVI Editor

![The BVI Editor showing the outline, settings and checks](../assets/editor-showcase.svg)

If you're setting up a study from scratch, open the BVI Editor and start with the Experiment block. You can add devices and routines before anything is plugged in. The Editor shows the defaults and checks your entries as you go, which is handy when you're working with two radios and can't quite remember which settings take a list.

The result is a plain JSON `.bvi` file. You can open it in the Monitor to run the study or in a text editor if you want to see exactly what's saved.

Start it from **BioView BVI Editor** in your app list, with **Edit Experiment Spec**
on a `.bvi` file's right-click menu (Windows, if chosen during installation; on
Windows 11 it is under **Show more options**), or from a terminal:

```bash
bioview-editor study.bvi
```

## The window

1. **Outline** is on the left. Pick the block you want to edit, or expand one of its lists (such as **Radios**, **DPIC loops**, **Custom pairs** or **Routines**). The list shows how many entries it has, and blocks with problems have a warning mark.
2. **Settings** fills the middle. The cards show the fields and what they accept. Choose **All** to see every section, or select one section if you already know where the setting lives.
3. **Checks** is on the right. A radio with three gain values for two channels, for example, will show up here. Click a problem to jump to its block. Below the checks you'll see the number of blocks, radios, routines and DPIC loops. If you want to see what the Editor will actually write, select **JSON** in the toolbar.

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

Open a new block and you'll see a lot of values already filled in. The grey ones are defaults. **Set** tells you which values the Editor will actually write to the file.

* **Set** beside a name means the Editor writes that value into the file. For an unset field, BioView uses the grey default.
* The **↻** button beside **Set** removes the setting from the file, so the
  default applies again. Clearing a text box does the same.
* On/off settings are switches, labelled **On** or **Off**.
* Lists, such as per-channel gains, are typed comma-separated: `40, 40`. For
  gains, levels, phases and the filter width, a single number applies to every
  channel.
* Durations can be typed as `90`, `90s`, `3m` or `2:30`.
* Hover a setting's name to see the key it is written as in the file.

## What you can type

As you type, the Editor checks the input against the type and range for that field.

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

Use the **BVI Editor** when you want to prepare a study or look through everything a device group supports. If you're already in the Monitor, open **Configure** to edit the study you've loaded and apply the changes the running devices support.
