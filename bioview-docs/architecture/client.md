# Acquisition client

In order to ensure BioView can work in a headless fashion end-to-end, we architectured it as a server-client system with the client being decoupled from the UI. The client is thus the layer that is responsible for communicating between the UI and the server, both data and controls. There are two subunits: `Client` handles discovery and commands, while `DataStreamer` reads frames from a second connection. These are typically all sent to the respective UI. 

--8<-- "includes/diagrams/acquisition-client.html"

## Discovery and control

The client discovers local addresses with a bounded thread pool to find other running BioView servers. Once connected, the client can enumerate devices, initialize groups, and send parameter changes. *For example, the Configurator uses this connection to list instruments and edit the properties each backend exposes.* A watchdog checks the control socket every few seconds. If the connection drops, it clears the client state and notifies the window. If you reach the server through a VPN, the client keeps the address that worked in case the advertised address belongs to the lab network.