# Configurator

![BioView Configurator displaying discovered devices](../assets/configurator-showcase.svg)

Before writing a study, take a look in the Configurator to see what the acquisition computer can actually find. This is also where you name your USRPs. It's much easier to recognize `ChestRadar` in a study than to remember which serial number you meant.

## Listing devices

Start **BioView Configurator**. Like the Monitor, it starts or reuses a server on
this computer and connects to it. **Discover devices** searches again, for example
after plugging something in.

Select a device to see its model, serial number, driver and stored name. If the list is empty, check **Acquisition backends** first. That panel tells you whether the server has UHD for USRPs, mpdev for BIOPAC or PortAudio for microphones. A driver marked **Not installed** comes with an explanation. If the driver is available, you can move on to checking the device connection.

## Naming a USRP

Select a radio, enter a name such as `ChestRadar` under **Device Name** and press **Save device name**. Use that name under `hardware` in the study configuration. BioView stores the association with the radio's serial number on the acquisition computer. If you move the radio to another computer, assign its name there too.

For a radio without a factory name, the Configurator can supply a name based on its model and serial number. You can use that name directly.

For BIOPAC and audio, choose the group name and channel `labels` in the `.bvi`. The Configurator still comes in handy here. For example, you can look up the exact name of the headset you want to put in the microphone's `device` setting.
