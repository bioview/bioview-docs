# Recording from another computer

![BioView Server showing connection settings and activity](../assets/server-showcase.svg)

If the instruments are attached to a lab computer and you want to run the study from your laptop, open **BioView Server** in the lab and the **Monitor** on your laptop. The Server handles the instruments and saves the recording. The Monitor gives you the controls and plots and plays any instructions you've configured for the participant.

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

Leave the Server window open for the session. When the Monitor connects, you'll see it in the connected-client list.

## On your computer

1. Open your `.bvi` in the Monitor.
2. Select **More…** in the status bar and scan for the server. If the acquisition computer is on another subnet or behind a VPN, use the keyboard button to enter its name or address.
3. Connect to that server, then select **Initialize**. The rest of the experiment works as it does with a local server.

## Things to know

* **Recordings are saved on the acquisition computer.** `save_dir` in your `.bvi`
  is a folder on that computer. If it does not exist there, the recording goes to
  the server's working folder and the Monitor's log names the file.
* **An empty plot grid can still use network bandwidth.** The server sends the available display sources even when you leave their plots hidden. For a USRP, increase `display_downsample_factor` to send fewer display samples and keep the same saved rate. BIOPAC and microphone streams use different display rules. [Streaming and recording](../architecture/streaming.md)
* **Check where the participant will hear the instructions.** Media play on the computer running the Monitor, so choose its audio output in the study configuration.
* Several Monitors (and a Configurator) can be connected to one server; they all
  see the same devices and the same stream.
* The handshake checks the BioView protocol name and version. The server applies **Who may connect** to decide which computers it admits.

For a headless acquisition computer, run the same server from a terminal:

```bash
bioview-server --allow local
```

`bioview-server --help` lists the options.
