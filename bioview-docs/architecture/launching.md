# Application Launch and Lifetime

Open a `.bvi` and BioView brings up the Monitor with your study loaded. Open a `.bvr` and you get the Viewer. The slightly less obvious part is what happens when you open the Monitor or Configurator. Both look for an acquisition server on this computer first, so opening another window usually means sharing the one you already have.

--8<-- "includes/diagrams/launch-routing.html"

## Entry points

If you're launching from a terminal, use the app's own command or pass `--role` to `bioview`. The app commands set that role for you. For example, `bioview-editor study.bvi` opens the file for editing, even though double-clicking it opens the Monitor.

```bash
bioview study.bvi
bioview --role editor study.bvi
bioview-configurator
bioview-viewer session.bvr
bioview-bug-reporter
bioview-server-app
bioview-server
```

Use `bioview-server-app` if you want a window with controls for the server, or `bioview-server` to run it directly in a terminal. See [Remote Recordings](../apps/remote.md) if the instruments are on another computer. In an installer build, the app can start a headless server by running the same bundled executable with `--role server`.

## One shared server

When the Monitor or Configurator opens, its launcher sends a discovery request to the local control port (8998 by default). A BioView reply tells it which server to use, including the port for display data. If there's no reply, the launcher starts a headless child process and tries discovery again. The server it starts has idle exit enabled.

--8<-- "includes/launch-lifetime.html"

### If two windows start at once

Both launchers can try to start a server. Only one child can bind the ports. If a child exits during startup, its launcher checks for the other server before trying to spawn again. If that retry also fails to find a server, you'll get a startup dialog with directions to Bug Reporter.

## Keeping the server alive

Suppose you open the Monitor and leave the file picker up while you go find your `.bvi`. There may be no client connection yet, but your window still needs the server. The discovery request gives the server a token for this window, called a **claim**. The launcher renews it every five seconds from a thread outside Qt, so a busy interface can keep its claim. A discovery request without a token, like a network scan, leaves no claim.

If the window crashes, the claim expires after three heartbeat intervals. An auto-started server waits 20 more seconds once it has no live claims or connected clients. That gives it time to stay up while another window is connecting.

## Shutting the server down

When a window closes, it stops sending heartbeats and releases its claim. The same request asks the server how many claims and client connections are left. The launcher can stop the server immediately if it started that process and both counts are zero. If the server doesn't reply or another window still needs it, the launcher leaves it running. The idle timer handles cleanup for auto-started servers. A separately started server follows its own idle-exit settings.

## Recovering from a lost connection

If the connection drops unexpectedly, the client can try connecting again. If you pressed **Disconnect** yourself, you'll need to connect again from the server selector.

If your local server goes away, the Monitor clears its old device state and can offer to start a replacement. You'll need to initialize the devices again before recording. If the interrupted file has a readable header, the Viewer can open it through the last complete record. See [what survives a crash](../guarantees/integrity.md#what-survives-a-crash).

## Server logs

In Bug Reporter, look for **Server** for acquisition and backend messages. Look for **Server console** if an auto-started server failed before its run log appeared. That log captures the child process's standard output and errors, including driver messages emitted outside Python logging. [Collect logs with BioView Bug Reporter](../contributing/reporting.md#collect-logs-with-bioview-bug-reporter)
