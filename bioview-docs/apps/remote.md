# Recording from another computer

![](/assets/server-showcase.svg)

Run the Server on the computer attached to the instruments and the Monitor on the operator's computer. The study's recording folder must be accessible to the Server. Participant instructions play on the computer running the Monitor.

--8<-- "includes/diagrams/remote.html"

## On the acquisition computer

1. Install BioView and the device drivers.
2. Name the radios with the [Configurator](configurator.md) on this computer.
3. Start **BioView Server** and press **Start server**.

| Setting | What it does |
| --- | --- |
| **Who may connect** | *This computer only*; *This computer and the local network*; *Ask me about anyone else* (the default: the server asks about remote addresses and remembers the answer for the session); or *Anyone, without asking*. |
| **Always allow** | Addresses or computer names admitted without asking. |
| **Control port**, **Data port** | 8998 and 8999 unless something else uses them. Both must be open in this computer's firewall. |

The window lists the connected clients. Leave it running for the whole
session.

## On your computer

1. Start the Monitor with your `.bvi`.
2. Open **More…** in the status bar. Scanning lists BioView servers on your local
   network. If the acquisition computer is not found (it is on another subnet, or
   behind a VPN), press the keyboard button and type its address or name.
3. Connect, then Initialize as usual.

## Things to know

* **Recordings are saved on the acquisition computer.** `save_dir` in your `.bvi`
  is a folder on that computer. If it does not exist there, the recording goes to
  the server's working folder and the Monitor's log names the file.
* **The display stream crosses the network; the save stream stays here.** The
  server sends display sources even if you have not selected them for plotting.
  For a USRP, `display_downsample_factor` reduces network traffic without changing
  the saved rate. BIOPAC and microphone display streams behave differently.
* **Instruction media play on your computer**, the one running the Monitor.
* Several Monitors (and a Configurator) can be connected to one server; they all
  see the same devices and the same stream.
* The handshake checks the BioView protocol name and version. The server applies **Who may connect** to decide which computers it admits.

For a headless acquisition computer, run the same server from a terminal:

```bash
bioview-server --allow local
```

`bioview-server --help` lists the options.
