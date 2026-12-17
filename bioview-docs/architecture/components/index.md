# Components and extensibility { #architecture }

Consider a study with a USRP and a microphone. The radio backend handles tuning and demodulation, and the microphone backend reads the audio input. The server chooses each backend from the group's type and runs it in its own process. Both accept the same acquisition commands and hand back named channels, so the same Monitor and recorder can work with both.

--8<-- "includes/diagrams/ownership.html"

## Where the hardware dependency ends

| Component | Responsibility | What the neighboring component receives |
| --- | --- | --- |
| Device backend | Open the instrument, configure its channels and acquire samples. | The server receives operation results, source descriptors, display samples and timestamped save chunks. |
| Acquisition server | Admit clients, coordinate device groups and write one recording. | A client receives control replies and a display stream. The Viewer can later read the recording from disk. |
| Acquisition client | Send commands, track group state and receive display frames. | The Monitor receives samples with source labels and can choose a different plot layout for each window. |
| BVI Editor and Viewer | Prepare a study or inspect a completed run. | The Editor writes a study configuration. The Viewer reads device rates, row descriptions and timestamps from the recording. |

## Extending acquisition

To add an instrument, start with the driver calls and the channels you want BioView to expose. Register the new type and its settings so the Editor and server can find it. Once the backend delivers samples, BioView handles plotting and saving. Add a device panel if the instrument needs its own live controls. [Adding a device backend](../adding-a-backend.md)

A new model that speaks an existing driver's protocol may fit the existing backend. For example, BioView uses one USRP backend for several radio families. Its family settings select the appropriate defaults, while the acquisition and delivery code remains shared. See [USRP radio groups](../../reference/usrp.md).

## Process lifetime and imports

The [launcher](../launching.md) starts or reuses the acquisition server. The [server](../server.md) owns device groups across client sessions. The [client](../client.md) manages a window's connection and display receiver. The Editor and Viewer can open their respective files offline.

## Package layout

If you're trying to find where something happens in code, start at `src/bioview/`. The apps are at the package root. The widgets, drivers and file readers each have a home below it.

| Module or subpackage | Contents |
| --- | --- |
| `launcher` | The one entry point: picks the app from `--role` or a document's suffix, and makes sure a server exists for apps that need one. |
| `monitor`, `configurator`, `viewer`, `editor`, `server_app`, `bug_reporter` | The app entry modules. |
| `ui` | Qt widgets shared by the apps, and the theme (`ui/theme.py`). |
| `client` | The Monitor's and Configurator's connection to a server: `Client`, its workers, local-server lifetime. |
| `server` | The headless server, the `Backend` base classes, the USRP, BIOPAC and microphone backends, and the shared save/display workers. |
| `formats` | `.bvr` reading (`open_bvr`), processed-recording writing, sync reports. |
| `signal_schemes` | CW, FMCW, pulsed Doppler, calibration overlay, DPIC balancer. |
| `diagnostics` | The known-issue catalogue (`known_issues.json`) that turns driver errors into advice. |
| `processing` | The Viewer's preprocessing stages and statistics. |
| `datatypes` | `DataSource`, the configuration classes and the [.bvi schema](../../reference/bvi-schema.md), worker base classes. |
| `utils` | Framing, bounded-queue policies, filtering, logging. |
| `protocol` | `Command`, `Response`, status enums, the handshake. |
| `constants` | Ports, timeouts, queue depths, version. |

### Layering

Import contracts in `pyproject.toml`, checked by `lint-imports`, enforce this
order; a module may import only the layers below it:

--8<-- "includes/diagrams/import-layers.html"

A second contract keeps `bioview.server` free of Qt, so the server runs headless and
a frozen server child never loads a GUI toolkit.
