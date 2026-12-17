# Supported Devices

BioView can record radio, physiology and audio signals in the same experiment. Connect each instrument to the computer running the [acquisition server](../../architecture/server.md), then open the [Configurator](../../apps/configurator.md) to check what the server can see. This is also where you'll find the names to use for radios and audio inputs in your study. If a device is missing, check **Acquisition backends** in the Configurator and see the [driver requirements](../../installation.md#driver-requirements).

<div class="grid cards" markdown>

- ![Radio with two RF connectors and a host connection](../../assets/devices/usrp.svg)

    **[Ettus USRP radios](usrp.md)**

    Use a USB or Ethernet USRP for RF sensing. The guide lists supported models and explains how to set up networked radios and name each radio in the Configurator.

- ![Physiology acquisition unit with four analog input ports](../../assets/devices/biopac.svg)

    **[BIOPAC MP units](biopac.md)**

    Use a BIOPAC unit for analog physiology signals such as ECG or respiration. This backend requires Windows and BIOPAC's separately installed Hardware API.

- ![Microphone connected by a cable](../../assets/devices/microphone.svg)

    **[Microphones](microphone.md)**

    Use a built-in microphone, USB headset or audio interface. If you're using an external input, select it by name and check the live trace before you record.

</div>

Once your instruments are connected, give each device group a block in your `.bvi` file. You can start with one device and add others as you go. [Designing an Experiment](../bvi-files.md)
