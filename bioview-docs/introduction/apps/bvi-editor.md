# BVI Editor

![The BVI Editor showing the outline, settings and checks](../../assets/editor-showcase.svg)

If you're setting up a study from scratch, open the BVI Editor and start with the Experiment block. You can add devices as blocks and even set up timed routines for repeated experiments. The Editor UI populates with input boxes for editable settings (each of which depends on the device type) and every value input is validated as specified, *which can be rather handy when you're working with two different devices and can't quite remember which settings take a list and which take a string.*

## The window

1. **Outline** is on the left. Pick the block you want to edit, or expand one of its lists (such as **Radios**, **DPIC loops**, **Custom pairs** or **Routines**). The list shows how many entries it has, and blocks with problems have a warning mark.
2. **Settings** fills the middle. The cards show the fields and what they accept. Choose **All** to see every section, or select one section if you already know where the setting lives.
3. **Checks** is on the right. A radio with three gain values for two channels, for example, will show up here. Click a problem to jump to its block. Below the checks you'll see the number of blocks, radios, routines and DPIC loops. If you want to see what the Editor will actually write, select **JSON** in the toolbar.

## Building a configuration

1. **New** creates a file with an Experiment block by default.
2. **Add block** lets you add device-specific blocks (such as USRPs, BIOPAC, etc), each of which may come with their defaults.
3. Select a list in the outline (Radios, Routines, …) and press **Add item** (it reads **Add radio**, **Add routine** and so on) to add a radio, routine, DPIC loop or custom pair.
4. Fill in the settings as you please. You can press **Rename** (or F2) to rename a block and you can press **Remove** to delete selected blocks or entries.
5. Finally, when you are done, click on **Save** to export it as a file. Previous versions are stored in the same directory as a `.bvi.bak` file.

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

* **Data type validation.** For example, you cannot type `fast` into a sample rate field, or a minus sign where only positive values make sense.
* **Data value validation.** Values outside allowed ranges (which may correspond to hardware limitations) are outlined in red as you type, along with the reason shown at the bottom of the window. Values in red are not saved until they are corrected so make sure everything is correct before you save.
* **Drop-down lists are commonly used** so that only valid options can be picked.
* Manually edited files may still contain a wrong value. These will show up in the UI outlined in red, and the section on **Checks** shows all of this.

## Settings the editor does not know

If a file holds keys BioView does not recognize (a typo, or a key from an older version), the editor keeps them as written and lists them under **Settings BioView does not recognize**, each with a button to remove it. They are also listed under
**Checks**.

A file with invalid JSON syntax, such as a missing comma or bracket, cannot be represented as a form. These need to be corrected in a text editor and then reopened in BVI editor.