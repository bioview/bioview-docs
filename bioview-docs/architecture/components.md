# Components and extensibility { #architecture }

Say you're recording a radar trace and a microphone in the same study. The radio backend tunes and demodulates the signal. The microphone backend reads the audio input. Each runs in its own process and gives the server the same things: named sources, display frames, and timestamped chunks for the recording. That's how the same Monitor and Viewer can work with both instruments.

--8<-- "includes/diagrams/ownership.html"

## Where the hardware dependency ends

| Component | What it owns |
| --- | --- |
| Device backend | Driver calls, channel definitions, and sample acquisition. |
| [Acquisition server](server.md) | Device groups, client sessions, and the shared recording. |
| [Acquisition client](client.md) | Sending commands and receiving status and display samples for a window. |
| BVI Editor and Viewer | Editing the study and reading the recording, respectively. Both can open their files offline. |

## Extending acquisition

Start with the driver calls and decide what channels you want to expose. Register the backend and its settings, then implement the shared acquisition commands and sample delivery. BioView takes care of timing, plotting, and recording once your backend hands over its chunks. Add a settings panel if the device needs live controls. [Adding a device backend](backend/adding-a-backend.md)

For a new model that uses an existing driver, look at what the backend already shares. The USRP backend, for example, uses family-specific defaults while keeping the same acquisition and delivery code. [USRP radio groups](backend/usrp.md)

## Package layout

The apps live at the root of `src/bioview/`. The [launcher](launching.md) picks the app and starts or reuses a server when needed.

| If you're looking for… | Start in |
| --- | --- |
| Widgets and app theme | `ui` |
| Connections and local-server lifetime | `client` |
| Device workers and recording | `server` |
| Waveforms, preprocessing, and file readers | `signal_schemes`, `processing`, `formats` |
| Study settings and source descriptors | `datatypes` |
| Driver messages, protocol types, and limits | `diagnostics`, `protocol`, `constants` |

### Layering

`lint-imports` checks the import order in `pyproject.toml`. The server has its own contract keeping it free of Qt so it can run headless.

--8<-- "includes/diagrams/import-layers.html"
