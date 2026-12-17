# Adding a device backend

## Currently Supported Backends 

Start with what your device already knows how to do. It can open a connection, configure channels and give you samples. A BioView backend wraps those operations and tells BioView which channel and time each sample belongs to. After that, the Monitor can plot your device and the recorder can save it alongside the others. For a single instrument, the microphone in `src/bioview/server/device/microphone/` is a good place to start.

## Register the type and its settings

When you put a new `type` in a `.bvi`, the reader needs to validate it, the Editor needs to know what to show and the server needs to know what to run. Here's where to wire those up in `src/bioview/`.

| Integration point | What to supply |
| --- | --- |
| `datatypes/devices.py` | A `DeviceType` value for the block's `type`. An additional model handled by an existing driver can use that family's type. |
| `datatypes/configuration/` | A `BaseConfig` subclass with `TYPE`, defaults and `KNOWN_KEYS`. Register it with `register_configuration` and import its module when the configuration package loads. |
| `datatypes/configuration/schema.py` | A `BlockSchema` in `BLOCKS` with a valid template, setting types, defaults, ranges and any repeated entries. The reader uses it during validation and the Editor uses it to build the form. |
| `ui/bvi_editor.py` | Add the block's initial name to `DEFAULT_NAMES`, which **Add block** uses when it creates a group. |
| `server/device/` | A device package exporting `BACKEND_CLASS` and `discover_devices()`. Add its loader to `server/device/__init__.py` so registration runs on server startup. |

In the microphone package, `BACKEND_CLASS` is `MicrophoneBackend`. Its `discover_devices()` returns a dictionary keyed by input name, with one metadata dictionary per input. Return an empty dictionary when discovery succeeds and finds nothing. Supply the device name in each entry and include identifiers such as model and serial when available. The Configurator uses the same discovery call for its device list.

For name-based discovery, use names that can be matched to a group's ID or to entries under `hardware`. If the driver can open instruments that it cannot enumerate, review the existing `listed_by_discovery(config)` hook in the BIOPAC package. Keep driver imports and availability checks in the hardware package so a missing driver can be reported for that family and the server can still load the others.

## Implement the lifecycle

Use `InstrumentBackend` for a group that selects one instrument from its hardware entries. It handles setting precedence, live-update dispatch and acquisition-worker startup and teardown. Use `Backend` directly when the group coordinates several instruments, as the USRP backend does. Both inherit the child command loop, response handling, logging and output workers.

The server constructs the backend in its own process and then spawns the child. Use the base constructor's arguments: `group_id`, `group_config`, `response_queue`, `data_output_queue`, `save_output_queue`, `discovered_devices` and `log_queue`. Open persistent driver handles in the child. If a subclass needs process-local locks or threads, follow the base class's `_LOCAL_STATE_KEYS` and `_init_local_state()` pattern.

| Hook | Device responsibility |
| --- | --- |
| `populate_data_sources()` | Populate `self.data_sources` with the group's channel identities, labels and display rates. The server must be able to describe the sources from the parent-side object. |
| `_initialize()` | Resolve the configured instrument and prepare it for acquisition. Return success when ready. Raise `DeviceError` with the device or driver reason when initialization fails. |
| `_start_streaming()` | Resume the save and display consumers with `_resume_consumers()`, start or resume acquisition, and return success once the device is streaming. The base command handler has already set up the output workers. |
| `_stop_streaming()` | Stop or pause acquisition and pause the consumers. Leave the group ready for another Start. |
| `_disconnect()` | Release the driver and worker resources, including those acquired before a partial failure. |
| `_queue_param_update(params)` | Apply supported runtime changes in the child. For `InstrumentBackend`, implement `_load_settings()` and device-specific `_apply_settings(restart)`. Use `RESTART_PARAMS` for changes that require reopening the instrument. |

For example, the microphone resolves an input during Initialize, opens its PortAudio stream at Start and closes it at Stop. A gain change updates the acquisition worker. A change to the input or sample rate requires reopening the stream. When a change affects exposed sources, the parent-side description and the worker's row order must agree. `InstrumentBackend` mirrors settings through `_apply_param_update_local()`.

## Deliver a chunk

For an ordinary multichannel instrument, arrange each display array as **channels × samples**. Provide a `DataSource` for each row, in ascending channel order, with a stable `(group_id, channel)` identity. Set `display_rate` to the rate the Monitor actually receives.

The capture worker can subclass `AcquisitionWorker` and call `deliver(save_item, display_data)`. For example, a two-channel microphone delivering 1,600 samples per channel at 16 kHz supplies 100 ms of data. Its first two chunks can have sample indices 0 and 1,600. The index advances by the number of samples **per channel**.

| Save field | Meaning |
| --- | --- |
| `data` | The rows of saved samples. Their count and order must match the recording description. |
| `sample_idx` | The device's index of the first saved sample in the chunk, in units of saved samples per channel. Preserve measurable gaps in this counter. |
| `t_wall` | The acquisition time of that first sample, expressed in Unix seconds. Map the device clock to host time or estimate the capture delay, as the microphone does. |

Pass `_worker_save_queue()` to the worker to honor the session's recording setting. In a display-only run, the worker can call `deliver(None, display_data)`. During recording, `SaveForwarder` adds the group ID. The base recording description uses `sample_rate` and the ordered display sources. Override `get_save_rate()` or `_save_rows()` for a different saved rate or row set. A backend with paired components also describes the pair in `describe_for_recording()`. See the [recording format](../reference/bvr-format.md).

The server uses these fields to align the new group with every other device in the recording. See [Synchronicity](../guarantees/synchronicity.md) for the timing guarantees and how to check them.

## Optional device capabilities

- **Dedicated Monitor controls.** Register a panel in `ui/settings_panel/settings_handler.py` (`DEVICE_PANELS`) when the instrument needs live controls. Channel selection and plotting use the common source descriptors.
- **Editable device properties.** Export `EDITABLE_PROPERTIES` and `set_device_config(device_info, config)` if the Configurator can change a device property. USRP naming uses this interface.
- **Long-running actions.** Advertise an action through `available_actions()` and implement `_run_action()`. The base class provides a worker thread, progress reporting and cancellation.
- **Hardware restrictions and faults.** Set `ONE_PER_SERVER` to an explanatory message if the driver permits only one group. Use `notify()` for initialization notices and `report_fault()` for acquisition faults that occur after a command has returned.

## Verify the integration

Give your driver fake a signal and timing you know in advance. Discover it, load a small study and save two runs without restarting the server (the second run checks that Stop left the group ready to start again). Open both files with `bioview.formats.open_bvr` and compare the device ID, labels, row order, rate and timing against what the fake sent. Try a missing device and a failed start too. The error should give the operator something they can act on.

In the BioView repository, `tests/server/test_backend_contract.py` checks registered packages and discovery. `test_backend_spawn_pickle.py` covers process-local state. `test_microphone_acquisition.py` and `test_e2e_fake_streaming.py` give examples at the worker and session levels. When distributing a new driver, include its platform dependencies in the appropriate installer and verify acquisition on the physical instrument.
