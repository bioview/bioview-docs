# TCP messages and framing

Each session uses two TCP connections. By default the client sends commands and receives JSON replies on port 8998. On port 8999 the server sends chunks of display data to the client.

| Connection | Frame, in transmission order |
| --- | --- |
| Control | 4-byte big-endian payload length, then the JSON payload |
| Display | 4-byte big-endian payload length, 4-byte big-endian header length, JSON header, then sample bytes |

## Commands

Only the enum *name* travels on the wire.

| Command | Purpose |
| --- | --- |
| `DISCOVER_SERVERS` | Server self-description: hostname, ip, version, live client count, advertised data sources. Also the handshake a client uses to tell a BioView server apart from any other listener on the port. |
| `CONNECT_SERVER` | Introduce a window as BioView, by protocol name and version; answered with `CONNECTED` and the server's details, or `ERROR` saying why not. |
| `DISCONNECT_SERVER` | Leave. |
| `SHUTDOWN_SERVER` | Ask the server to exit; answered only for a client on the server's own machine. The last window to close sends it to a server it spawned. |
| `DISCOVER_DEVICES` | Resolve the device *groups* declared in a loaded configuration against what is attached. |
| `LIST_DEVICES` | Config-free enumeration of everything attached right now, plus each backend's editable-property schema. What the Configurator asks. |
| `SET_DEVICE_CONFIG` | Apply a Configurator edit to one device. |
| `INITIALIZE_DEVICES` | Bring the configured device groups up. |
| `START_STREAMING` / `STOP_STREAMING` | Start and pause acquisition across every initialized device. A successful start names the file being recorded (`recording`, a path on the server) and lists `warnings` about it, such as a save folder the server does not have. |
| `GET_DEVICE_STATUS` | Return group states, errors, notices, sources and faults. `device_actions` lists available actions by group. `action_states` reports progress and results by group and action name. |
| `UPDATE_RUNNING_PARAMETER` | Send a parameter change to a device group and return its current source list. |
| `RUN_DEVICE_ACTION` | Start an advertised action, such as a USRP group's DPIC balance. The client polls `GET_DEVICE_STATUS` for completion. |
| `CANCEL_DEVICE_ACTION` | Request cancellation of the active action on the specified group. |
| `MARK_EVENT` | Add an annotation, stamped on arrival, to the recording being written. Refused when nothing is being recorded. |

## Responses

`SUCCESS`, `ERROR` and `WARNING`; `CONNECTED`, the answer to a handshake; and
the device-operation responses `DEVICE_CONNECTING`, `DEVICE_LIST` and
`DEVICE_CONFIG_UPDATED`.

## Device status

`DeviceStatus` is one of `Not Initialized`, `Available`, `Unavailable`,
`Connecting`, `Connected`, `Streaming`, `Disconnected`.

`ClientStatus` is ordered by connectivity so checks can compare levels:

```
DEFAULT (-1) < SERVER_DISCONNECTED < SCANNING < SERVER_CONNECTED
             < DEVICES_DISCOVERED < DEVICES_CONNECTED < STREAMING
```

## Timeouts

All of these live in `bioview.constants.network`.

| Constant | Value | Used for |
| --- | --- | --- |
| `HANDSHAKE_TIMEOUT` | 5 s | The handshake. |
| `CONTROL_RESPONSE_TIMEOUT` | 5 s | Ordinary control exchanges. |
| `DEVICE_OP_COMMAND_TIMEOUT` | 30 s | `LIST_DEVICES` and other backend walks. |
| `DEVICE_OP_POLL_INTERVAL` | 2 s | How often `GET_DEVICE_STATUS` is polled during a long device operation. |
| `STREAMING_COMMAND_TIMEOUT` | 45 s | `START_STREAMING` / `STOP_STREAMING`. |
| `DISCOVER_TIMEOUT` | 120 s | Device discovery. |
| `DISCOVERY_CACHE_TTL` | 60 s | How long a discovery result is reused. |
| `INIT_TIMEOUT_USRP` | 300 s | USRP initialization. |
| `INIT_TIMEOUT_DEFAULT` | 120 s | Other backends. |
| `DEVICE_ACTION_POLL_INTERVAL_S` | 0.5 s | Interval between action status requests. Each action advertises its own timeout. |
| `SESSION_TEARDOWN_TIMEOUT` | 10 s | Stopping a run and leaving the server when a window closes. |

`STREAMING_COMMAND_TIMEOUT` is a backstop for a server that has stopped
answering, not a budget for a slow device. The server starts every device at once
and bounds each one itself — 5 s for a start, 15 s for a stop — so it answers
with an error naming the device long before the wire timeout fires. Those
per-device limits reflect the lifecycle of the acquisition workers: streaming
normally resumes threads created during initialization. A failure to respond
within this interval is treated as an unresponsive device.

Opening the device is where the time goes, and `INIT_TIMEOUT_USRP` is sized for
it: USB enumeration, FPGA and CODEC bring-up and clock locking.

## The handshake

`CONNECT_SERVER` carries the protocol identifier (`bioview`), `protocol_version` (currently 2) and a `client_info` object. The server checks the protocol identifier and version before applying its admission policy. The application version in `client_info` helps diagnose a mismatch.

Use `--allow loopback` to restrict connections to the server computer. `--local` selects the broader `local` admission policy, which also allows private network addresses.

## Data sources

A `DataSource` addresses one physical stream:

```json
{"group_id": "BIOPAC", "channel": 0, "label": "Ch1", "display_rate": 1000.0}
```

Identity is `(group_id, channel)`. `label` is a display name that can change
freely, so it is excluded from equality and hashing — sources are used as dict
keys for routing. The UI name is `"<group_id>: <label>"`.
