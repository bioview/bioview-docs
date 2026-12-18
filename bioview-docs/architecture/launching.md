# Application Lifetimes

BioView clients (monitor and configurator) usually launch with a concurrent BioView server in the background if an existing server is not detected, i.e. you can have 5 different windows and they will all share the same server. With Viewer, it is much simpler since there is no server needed to be launched (the primary purpose being interfacing with devices). 

--8<-- "includes/diagrams/launch-routing.html"

## Entry points

From a terminal, use the app's command or pass `--role` to `bioview`. For example, `bioview-editor study.bvi` opens the study for editing.

```bash
bioview study.bvi
bioview --role editor study.bvi
bioview-configurator
bioview-viewer session.bvr
bioview-bug-reporter
bioview-server-app
bioview-server
```

Use `bioview-server-app` if you want a window with controls for the server, or `bioview-server` to run it directly in a terminal. See [Remote Recordings](../introduction/apps/remote.md) if the instruments are on another computer. The latter is useful for headless deployments such as Raspberry PIs, etc. All clients are run using a launcher which, at first, probes the local control port to identify the server and its display port. If nothing replies, the launcher starts a headless server and probes again.

--8<-- "includes/launch-lifetime.html"

If two windows start at once, both launchers can try to start a server. However, since the port numbers are fixed, only one child will really bind the ports. The other child's launcher will then simply check for existing servers and connect to the one created. If this does not happen, that's a bug and should be [reported](../contributing/reporting.md)

This leaves us with a fun problem: when do we close the server? Well, we ensure that servers have a keep-alive mechanism built into them. This lets us ensure that servers are closed after a timeout in case all clients connected to it are closed through a crash. This gives it time to stay up while another window is connecting which is kinda useful in practice. For controlled closures, the launcher stops providing the server its heartbeat ping and asks the server to release it. The server will attempt to do so and return the remaining window and client counts. If the server started the client and client counts are down to zero, it will shut down. If not, it will wait for a bit, similar to how the crash scenario works, and eventually exit if no client connects to it.

Now, if a server connection goes away, clients clear their old device states and can offer to start a replacement. For Monitor, this means that you'll need to initialize the devices again before recording.

## Server logs

In Bug Reporter, look for **Server** for acquisition and backend messages. Look for **Server console** if an auto-started server failed before its run log appeared. That log captures the child process's standard output and errors, including driver messages emitted outside Python logging. [Collect logs with BioView Bug Reporter](../contributing/reporting.md#collect-logs-with-bioview-bug-reporter)
