# Launching and process lifetime

The launcher selects an application from `--role` or the suffix of the supplied
file. Before opening the Monitor or Configurator, it also locates an existing
local server or starts one. The Editor and Viewer operate directly on files and
do not require an acquisition server.

| Role | What it does |
| --- | --- |
| `monitor` (default) | Opens the Monitor. |
| `configurator` | Opens the Configurator. |
| `viewer` | Opens the Viewer; no server needed. |
| `editor` | Opens the BVI Editor; no server needed. |
| `server-app` | Opens the windowed server app. |
| `server` | Runs a headless server, either directly or as a child started by the launcher. |

## Entry points

```bash
bioview                  # Monitor
bioview-monitor          # Monitor
bioview-configurator     # Configurator
bioview-viewer           # Viewer
bioview-editor           # BVI Editor
bioview-server-app       # Server app
bioview-server           # headless server

python -m bioview.launcher --role monitor
```

A document on the command line with no `--role` picks the app from its suffix
(`client.documents.ROLE_BY_SUFFIX`): a `.bvr` opens the Viewer and a `.bvi` the
Monitor, which takes the path as its configuration. This is what makes a
double-clicked file work, since the operating system passes only the path.

The frozen bundle is one binary that re-execs itself with `--role server` to
spawn its own server.

## One shared server

When you open the Monitor or Configurator, the launcher looks for a BioView
server on the local control port (8998 by default). It checks the discovery
handshake so an unrelated program using that port is not mistaken for a server.

If a server replies, the app reuses it. Otherwise, the launcher starts a
detached server with `--local` and `--exit-when-idle`, then probes again.
The app receives the selected control port; the server advertises its data
port in the discovery reply. This also works for servers using custom ports.

--8<-- "includes/diagrams/launching.html"

### If two windows start at once

Only one server can bind the listening ports. The other child exits on the bind
error, and its launcher reuses the server that started successfully. Binding
uses `SO_EXCLUSIVEADDRUSE` on Windows and the corresponding socket behavior
on POSIX systems.

If no server answers, the launcher retries the spawn once. If that also fails,
it shows a dialog pointing to `server.log` and does not open the acquisition window.

## Keeping the server alive

A window may need its server before it has a protocol connection. For example,
the Monitor waits for you to choose a configuration before building its client.
The server must stay available while that dialog is open.

Each window therefore holds a **claim**: an opaque token renewed by a heartbeat
on the control port. The heartbeat runs in a daemon thread outside Qt, so a
blocked GUI event loop does not stop it. The server retains a claim for three
heartbeat intervals; a window that crashes eventually loses its claim.

The server is in use while it has **connected clients or live window claims**.
Its idle-exit countdown runs only when both are absent. The discovery probe
also establishes the claim, preventing a reused server from exiting between
discovery and connection. A probe without a token, such as a subnet scan, does
not establish a claim.

## Shutting the server down

A closing window releases its claim and asks the server for the remaining
window and client counts in the same exchange. It requests shutdown only when:

* it originally spawned that server;
* no other window holds a claim;
* no clients remain connected.

If the counts cannot be read, the window leaves the server running. The
idle-exit timer can close it later without risking another window's session.

??? note "Why the server tracks claims"

    Earlier versions used a PID registry in `windows.json`. Server-side claims
    avoid a shared lock file, stale registry entries, and reused process IDs.
    The server can decide directly whether any window still needs it.

## Recovering from a lost connection

The client watches the control socket and reports when the server connection
is lost. A loss re-enables connection retries; a deliberate Disconnect does
not. This keeps an intentional disconnection from being undone automatically.

For a lost local server, the window offers to start a replacement. The new
server has no initialized devices, and the interrupted recording cannot
resume, so replacement requires a choice in the dialog. The window clears its
old device state whether or not you restart.

If the replacement fails, the dialog shows the reason and offers another try,
continuing without it, or quitting.

## Server logs

A GUI-spawned server is detached and windowless, so its stdout and stderr are
redirected to `server.log` in the BioView cache directory. Start there when a device will not initialize; it contains server and backend
messages that may not be visible in the window.
