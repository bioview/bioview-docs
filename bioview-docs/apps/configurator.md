# Configurator

![](/assets/configurator-showcase.svg)

Use the Configurator to find the inputs available on an acquisition computer. For a USRP study, assign each radio a name here and use that name in the study configuration.

## Listing devices

Start **BioView Configurator**. Like the Monitor, it starts or reuses a server on
this computer and connects to it. **Discover devices** searches again, for example
after plugging something in.

Each device is listed with its name, type and model, serial number and status.
Select one to see its details on the right: its model, serial, the driver that
opens it, and the name stored for it. **Acquisition backends** shows each driver the
server has (UHD for USRPs, mpdev for BIOPAC units, PortAudio for microphones);
an unavailable backend is marked **Not installed**, with an explanation. This
distinguishes driver availability from the presence of an attached instrument.

## Naming a USRP

Select a radio, enter a name such as `ChestRadar` under **Device Name** and press **Save device name**. Use that name under `hardware` in the study configuration. BioView stores the association with the radio's serial number on the acquisition computer. If you move the radio to another computer, assign its name there too.

For a radio without a factory name, the Configurator can supply a name based on its model and serial number. You can use that name directly.

BIOPAC units and microphones are named in the `.bvi` itself, by the block's name
and `labels`, so they have nothing to edit here. The Configurator still lists them,
which is a quick way to find the exact name of an audio input.
