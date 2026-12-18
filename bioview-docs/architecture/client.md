# Acquisition client

You use the same window to press **Start** and watch the plots. Under the hood, `Client` handles discovery and commands, while `DataStreamer` reads frames from a second connection. The Monitor processes those frames through queued Qt signals so the socket receiver can keep reading while the interface updates.

--8<-- "includes/diagrams/acquisition-client.html"

## Discovery and control

Discovery probes local addresses with a bounded thread pool. Once connected, the client can enumerate devices, initialize groups, and send parameter changes. The Configurator uses this connection to list instruments and edit the properties each backend exposes.

A watchdog checks the control socket every few seconds. If the connection drops, it clears the client state and notifies the window. If you reach the server through a VPN, the client keeps the address that worked in case the advertised address belongs to the lab network.

Debug logs show the command, reply and elapsed time. Routine `GET_DEVICE_STATUS` polling is omitted from that trace so you can find the exchange you care about.

```
-> START_STREAMING (Experiment={4 key(s): ...}, USRP={29 key(s): ...})
<- START_STREAMING: SUCCESS -- Data streaming started successfully in 812 ms
```

## Routine instructions

The Monitor plays instructions on its own computer. `InstructionController` owns one active instruction and releases its timers, windows, player and audio output when it stops. Starting another instruction first stops the previous one. Missing files and media failures show up in the log. [Monitor routines](../apps/monitor.md#routines)

## Recording

The Monitor sends the folder, file name and routine label with `START_STREAMING`. The reply gives the actual path on the server and any warnings that affect saving. Stop pauses the backends and leaves the display connection ready for the next run. [Streaming and recording](streaming.md)
