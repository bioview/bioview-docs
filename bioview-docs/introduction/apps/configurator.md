# Configurator

![BioView Configurator displaying discovered devices](../../assets/configurator-showcase.svg)

Before running a study, take a look in the Configurator to see what devices the acquisition computer can actually find. The UI also lets you rename your devices *(such as to something human-readable like "Chest Sensor" instead of S/N ABCD1234)* and other related configurations *(support for this may vary across each backend)*.

To list devices, start **BioView Configurator**. Like the Monitor, it starts or reuses a server on this computer and connects to it. **Discover devices** searches again, for example after plugging something in.

Select a device to see its model, serial number, driver and stored name. If the list is empty, check **Acquisition backends** first. That panel tells you whether the server has the appropriate drivers available. If someone are missing, you will see **Not installed** being marked for the device as well as an explanation. If the driver is available, you can move on to checking the device connection.