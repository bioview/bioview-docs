# Installation

Installing BioView is rather easy... all you really should need to do is [download the correct installer](https://en.wikipedia.org/wiki/User_error) for your system using one of the links below -

| OS | File | Additional Instructions |
| --- | --- | --- |
| Windows 11 (x64) | `BioView-Setup-win64.exe` | As easy as click and run :) |
| macOS (Apple Silicon) | `BioView-macOS.dmg` | Drag every app in the disk image to Applications. |
| Linux (x64) | `BioView.flatpak` | Most distros have a suitable app store that will launch the installer on click but if not, you can just ```flatpak install BioView.flatpak``` |

![](https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSJu4TWhuNl0RjLoVyIdAmnCMXIrRIa7q7-ERp1txiRaA&s=10)

*Note that installers are not yet code-signed (we are working on it!), so Windows SmartScreen and macOS Gatekeeper may warn about them. Choose to run or open the file anyway.*

!!! info "Dependencies"
    Installers have been built to include everything needed to interface with supported firmware. However, this does require you to have drivers installed for the hardware you want to use *(basically, if your devices can't be identified by your PC, they won't be identified by BioView as well)*.

### Driver Requirements

Based on the current [supported devices](), the following drivers may be needed to be installed. Further, depending upon licensing and manufacturer availability, not every hardware device may work on all operating systems.

| Device Type | Driver Source | Supported Operating Systems |
| --- | --- | --- |
| NI USRP | [Ettus](https://files.ettus.com/manual/page_install_binary.html) | Windows, macOS, Linux |
| BIOPAC | [BIOPAC Hardware API](https://www.biopac.com/product/api-biopac-hardware/) | Windows |
| Microphone |  | Windows, macOS, Linux |

!!! info "Usability"
    Note that not having a driver will not prevent BioView from functioning... it will just not acquire data from those devices.