# Cleanup and exception-handling review

Review date: October 14, 2026. Locations in the table refer to the source snapshot
at the start of this review, before the edits moved line numbers.

## Processing design

The pipeline has one ordered stage registry. It executes only active stages and
uses each stage's configuration prefix to supply its settings. The unused
`Processed.applied` list and closure-based identity tracking were removed.
`Processed.notes` is now a result field, preserving the Viewer warnings without a
computed property or an otherwise-unused repair-count field.

`_as_float` was a one-line forwarding wrapper and was inlined as
`np.asarray(..., dtype=np.float64)`. `_finite` was called by the pipeline and was
not dead code: its interpolation policy is still necessary. That logic now uses
`np.isfinite`, `np.flatnonzero` and `np.interp` directly in the pipeline. Missing
endpoint values extend the closest finite value; an entirely non-finite row
becomes zero. `np.nan_to_num` would change that policy and was not substituted.

Moving averages and RMS use SciPy's `uniform_filter1d` with nearest-edge padding
and float64 output, preserving fractional means for integer arrays. Linear
detrending uses `scipy.signal.detrend`; higher-order fitting remains a scaled
NumPy polynomial fit. The thinned moving-median baseline is retained: it is a
sampling/performance policy, not an equivalent replacement for a full-resolution
median filter.

Fourteen groups of mutually exclusive value comparisons became `match`
statements. Repeated per-Tx command construction was collapsed to one validated
command-name construction and queue operation. Independent conditions, range checks and early validation guards
remain `if` statements.

## Unused declarations

Removed unused `emit_signal`, `suppress_stdout`, `differential_phase`, `as_rows`,
`DIAGNOSTIC_LEVELS`, `BAND_TYPES`, and duplicated preprocessing mode constants,
together with their exports and tests that exercised only dead implementations.
The trivial `unpack_record` wrapper was replaced with the existing
`RECORD_STRUCT.unpack_from` API at its test/reader call sites. Unused CW and
pulsed-Doppler receive factories were removed; transmit-generation checks remain.
The two write-only `source.prev_phase` assignments were removed.

The repository explicitly retains the planned FMCW/CDMA receive processors and
the base machinery they require. Qt virtual methods, string-dispatched Viewer
actions, console entry points, serialized result fields and references that own
active timers are not dead just because a static scanner cannot see their
consumers. The audit used Vulture at 60% confidence plus caller searches; the
normal 80% check remains part of analysis.

## Why two suppression blocks remain

All 72 original suppression sites were inspected: 70 were removed, including all
54 `suppress(Exception)` blocks. There are two justified narrow cases:

* `utils/queues.py` ignores only `queue.Empty` when another consumer wins the
  race between a full-queue put and removal of the oldest entry. `empty()` cannot
  eliminate this race.
* The concurrent-client retirement test ignores only `OSError` from a probe of
  the server that the test is deliberately shutting down.

Neither case discards arbitrary implementation failures. Other expected
external errors now use explicit, narrow handling and diagnostics. Cleanup uses
ownership, `finally`, context managers or `ExitStack`. An unexpected error is
allowed to propagate rather than being described as a successful cleanup.

## Site-by-site decisions

| Original site | Exceptions | Decision | Reason |
| --- | --- | --- | --- |
| `src/bioview/client/handler.py:320` (`_send_command_locked`) | `Exception` | Removed | The control lock owns the socket. Timeout changes are restored in finally, including a previous blocking timeout of None. |
| `src/bioview/client/handler.py:341` (`_send_command_locked`) | `Exception` | Removed | The control lock owns the socket. Timeout changes are restored in finally, including a previous blocking timeout of None. |
| `src/bioview/client/handler.py:597` (`_do_connect_to_server`) | `Exception` | Removed | Socket cleanup uses the shared close_socket boundary, which logs OSError and does not hide invalid object state. |
| `src/bioview/client/handler.py:612` (`_do_connect_to_server`) | `Exception` | Removed | Socket cleanup uses the shared close_socket boundary, which logs OSError and does not hide invalid object state. |
| `src/bioview/client/handler.py:634` (`_do_connect_to_server`) | `Exception` | Removed | Socket cleanup uses the shared close_socket boundary, which logs OSError and does not hide invalid object state. |
| `src/bioview/client/handler.py:638` (`_do_connect_to_server`) | `Exception` | Removed | Socket cleanup uses the shared close_socket boundary, which logs OSError and does not hide invalid object state. |
| `src/bioview/client/handler.py:677` (`disconnect_from_server`) | `Exception` | Removed | Socket cleanup uses the shared close_socket boundary, which logs OSError and does not hide invalid object state. |
| `src/bioview/client/handler.py:682` (`disconnect_from_server`) | `Exception` | Removed | Socket cleanup uses the shared close_socket boundary, which logs OSError and does not hide invalid object state. |
| `src/bioview/client/handler.py:894` (`_stop_data_streamer`) | `Exception` | Removed | Stop and join the owned receiver explicitly. Failure to stop within the deadline raises rather than discarding a running thread. |
| `src/bioview/client/handler.py:1181` (`shutdown_session`) | `Exception` | Removed | Expected network loss during session shutdown is reported through a warning; only OSError is handled. |
| `src/bioview/client/handler.py:1188` (`shutdown_session`) | `Exception` | Removed | Expected network loss during session shutdown is reported through a warning; only OSError is handled. |
| `src/bioview/client/local_server.py:103` (`_beat`) | `Exception` | Removed | server_info already handles network unavailability. A second blanket guard only hides other failures. |
| `src/bioview/client/local_server.py:148` (`_spawn_server`) | `Exception` | Removed | try/finally closes the parent log handle after spawn. Open, write and close failures are reported without losing ownership of the child process. |
| `src/bioview/client/local_server.py:217` (`_terminate`) | `Exception` | Removed | Use TimeoutExpired for process deadlines and ProcessLookupError for the exit race. Terminate, kill and reap explicitly; other errors propagate. |
| `src/bioview/client/local_server.py:222` (`_terminate`) | `Exception` | Removed | Use TimeoutExpired for process deadlines and ProcessLookupError for the exit race. Terminate, kill and reap explicitly; other errors propagate. |
| `src/bioview/client/workers.py:64` (`_emit`) | `RuntimeError` | Removed | The worker owns its signal holder for the duration of run; Qt disconnects destroyed receivers. A dead signal holder is a lifecycle bug. |
| `src/bioview/client/workers.py:77` (`run`) | `OSError` | Removed | Socket closure uses the shared, diagnostic OS-error boundary. |
| `src/bioview/client/workers.py:104` (`run`) | `OSError` | Removed | Socket closure uses the shared, diagnostic OS-error boundary. |
| `src/bioview/client/workers.py:184` (`_emit_progress`) | `RuntimeError` | Removed | The worker owns its signal holder for the duration of run; Qt disconnects destroyed receivers. A dead signal holder is a lifecycle bug. |
| `src/bioview/client/workers.py:267` (`run`) | `Exception` | Removed | Configure the receiver socket during construction. A failed setup is visible before a worker starts. |
| `src/bioview/launcher.py:41` (`_report_startup_failure`) | `Exception` | Removed | The application requires Qt. Startup error reporting already prints to stderr; GUI implementation failures should remain visible. |
| `src/bioview/monitor.py:958` (`_close_reinit_dialog`) | `RuntimeError` | Removed | The Monitor owns the progress dialog; normal close/delete operations must not hide a broken lifetime. |
| `src/bioview/server/admission.py:70` (`is_own_machine`) | `ValueError` | Removed | Malformed IP input follows an explicit ValueError branch rather than an exception-suppression block. |
| `src/bioview/server/admission.py:254` (`_ask_tk`) | `Exception` | Removed | The prompt tracks whether its root was already destroyed by the timeout callback, preventing a second destroy. |
| `src/bioview/server/admission.py:269` (`resolve_hostnames`) | `ValueError` | Removed | Malformed IP input follows an explicit ValueError branch rather than an exception-suppression block. |
| `src/bioview/server/admission.py:272` (`resolve_hostnames`) | `OSError` | Removed | A failed trusted-host DNS lookup is reported; the IP/hostname alternatives are explicit. |
| `src/bioview/server/common/save.py:348` (`work`) | `Exception` | Removed | A flush failure is a recording error: catch only OSError and report it. |
| `src/bioview/server/datatypes/backend.py:322` (`publish_balance_progress`) | `Exception` | Removed | The explicitly lossy progress queue uses the shared drop-oldest policy, preserving the newest progress instead of swallowing every put error. |
| `src/bioview/server/device/biopac/backend.py:187` (`_disconnect`) | `Exception` | Removed | A failed device disconnect must reach the backend command error handler instead of reporting a successful disconnect. |
| `src/bioview/server/device/biopac/utils.py:39` (`_query_memory_integrity`) | `Exception` | Removed | One COM context pairs successful initialization with uninitialization and handles only RPC_E_CHANGED_MODE as an existing apartment. |
| `src/bioview/server/device/biopac/utils.py:51` (`_query_memory_integrity`) | `Exception` | Removed | One COM context pairs successful initialization with uninitialization and handles only RPC_E_CHANGED_MODE as an existing apartment. |
| `src/bioview/server/device/biopac/utils.py:70` (`_run`) | `Exception` | Removed | Expected WMI/import/OS probe failures are diagnosed. Unexpected worker errors are logged and transferred to the caller; errors completed within the probe deadline are re-raised. |
| `src/bioview/server/device/biopac/utils.py:174` (`_usb_vid_pid`) | `Exception` | Removed | Marker checks and string slicing need no exception guard. |
| `src/bioview/server/device/biopac/utils.py:239` (`_discover_devices_list`) | `Exception` | Removed | One COM context pairs successful initialization with uninitialization and handles only RPC_E_CHANGED_MODE as an existing apartment. |
| `src/bioview/server/device/biopac/utils.py:279` (`load_mpdev_dll`) | `OSError` | Removed | DLL-directory setup and DLL loading are one attempted candidate, with a managed directory handle. Failures appear in the final list of attempted paths. |
| `src/bioview/server/device/microphone/acquire.py:149` (`cleanup`) | `Exception` | Removed | Reuse the shared queue-drain policy; normal Empty/closed queue states terminate draining. |
| `src/bioview/server/device/microphone/backend.py:112` (`_teardown_capture`) | `Exception` | Removed | Take ownership of the stream, stop it, close in finally, and retire the worker in an outer finally. Failures propagate after cleanup. |
| `src/bioview/server/device/microphone/backend.py:114` (`_teardown_capture`) | `Exception` | Removed | Take ownership of the stream, stop it, close in finally, and retire the worker in an outer finally. Failures propagate after cleanup. |
| `src/bioview/server/device/microphone/utils.py:91` (`_default_input_index`) | `Exception` | Removed | Handle only documented PortAudioError failures with an explicit diagnostic/fallback. Malformed objects and conversion bugs propagate. |
| `src/bioview/server/device/microphone/utils.py:203` (`describe_input`) | `Exception` | Removed | Handle only documented PortAudioError failures with an explicit diagnostic/fallback. Malformed objects and conversion bugs propagate. |
| `src/bioview/server/device/microphone/utils.py:225` (`supports_input`) | `Exception` | Removed | Catch only PortAudioError, report probe-close failure, and reject that probe instead of reporting success. |
| `src/bioview/server/device/microphone/utils.py:239` (`negotiate_samplerate`) | `Exception` | Removed | Handle only documented PortAudioError failures with an explicit diagnostic/fallback. Malformed objects and conversion bugs propagate. |
| `src/bioview/server/device/usrp/backend.py:118` (`load_numpy_bindings`) | `RuntimeError` | Removed | The zero-length UHD binding warm-up retains a narrow RuntimeError boundary, now logged at debug. Real acquisition errors remain observable. |
| `src/bioview/server/server.py:96` (`close`) | `Exception` | Removed | Shared close_socket handles only logged OS failures. Invalid objects and other programming errors propagate. |
| `src/bioview/server/server.py:246` (`start`) | `Exception` | Removed | Shared close_socket handles only logged OS failures. Invalid objects and other programming errors propagate. |
| `src/bioview/server/server.py:328` (`_handle_shutdown_request`) | `Exception` | Removed | Shared close_socket handles only logged OS failures. Invalid objects and other programming errors propagate. |
| `src/bioview/server/server.py:338` (`_complete_connection`) | `Exception` | Removed | The transport already reports send failures. An outer blanket guard hid unrelated defects and added no recovery. |
| `src/bioview/server/server.py:355` (`_complete_connection`) | `Exception` | Removed | The transport already reports send failures. An outer blanket guard hid unrelated defects and added no recovery. |
| `src/bioview/server/server.py:372` (`_complete_connection`) | `Exception` | Removed | Shared close_socket handles only logged OS failures. Invalid objects and other programming errors propagate. |
| `src/bioview/server/server.py:1122` (`_initialize_devices_work`) | `Exception` | Removed | Backend shutdown checks whether a process started or already exited. Central shutdown handling reports OS failures and propagates programming errors. |
| `src/bioview/server/server.py:1695` (`main`) | `Exception` | Removed | Install handlers only on the main thread; unsupported platform signal names are skipped explicitly. |
| `src/bioview/signal_schemes/dpic.py:163` (`_report`) | `Exception` | Removed | Progress callback failures propagate; a reporting implementation bug must not be silently ignored. |
| `src/bioview/ui/config_editor.py:277` (`_read_source`) | `OSError, UnicodeDecodeError` | Removed | File/encoding failure is logged before editing the already-loaded configuration snapshot. |
| `src/bioview/ui/settings_panel/device_settings.py:193` (`_display_filter_box`) | `TypeError, ValueError` | Removed | Convert configuration values separately, report invalid input, then apply the documented fallback default to the widget. |
| `src/bioview/ui/settings_panel/device_settings.py:220` (`_cutoff_spin`) | `TypeError, ValueError` | Removed | Convert configuration values separately, report invalid input, then apply the documented fallback default to the widget. |
| `src/bioview/utils/network.py:21` (`set_exclusive_bind`) | `AttributeError, OSError` | Removed | Select the platform socket option explicitly. Failure to establish the requested listener semantics propagates. |
| `src/bioview/utils/network.py:24` (`set_exclusive_bind`) | `OSError` | Removed | Select the platform socket option explicitly. Failure to establish the requested listener semantics propagates. |
| `src/bioview/utils/network.py:71` (`lookup`) | `Exception` | Removed | Optional address lookup handles only a diagnosed OSError. |
| `src/bioview/utils/network.py:91` (`get_local_addresses`) | `Exception` | Removed | get_ip already returns loopback on a routing error; the outer blanket guard was redundant. |
| `src/bioview/utils/queues.py:44` (`put_drop_oldest`) | `queue.Empty` | Retained | A consumer can empty the queue between put_nowait raising Full and get_nowait. Checking empty() first would race too; only queue.Empty is ignored. |
| `tests/client/test_connection_loss.py:44` (`socket_pair`) | `OSError` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/conftest.py:30` (`idle_server`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/fakes/fixtures.py:22` (`server`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/fakes/fixtures.py:24` (`server`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/fakes/fixtures.py:27` (`server`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/fakes/server.py:70` (`command`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/fakes/server.py:129` (`close`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/hardware/test_hardware_smoke.py:118` (`test_full_lifecycle_on_attached_devices`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/hardware/test_usrp_signal_path.py:110` (`streaming_usrp`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/hardware/test_usrp_signal_path.py:112` (`streaming_usrp`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/hardware/test_usrp_signal_path.py:114` (`streaming_usrp`) | `Exception` | Removed | Cleanup now runs directly, in finally, or through ExitStack. Failures surface while remaining cleanup still runs; server fixtures use Server.stop instead of duplicating backend shutdown. |
| `tests/server/test_concurrent_clients.py:98` (`run`) | `OSError` | Retained | This test probes a server while requiring it to retire. A refused/reset probe is expected; only OSError is ignored. |

## Library contracts consulted

* [SciPy uniform_filter1d](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.uniform_filter1d.html)
* [SciPy detrend](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.detrend.html)
* [NumPy nan_to_num](https://numpy.org/doc/stable/reference/generated/numpy.nan_to_num.html)
* [sounddevice driver exceptions](https://github.com/spatialaudio/python-sounddevice/blob/master/src/sounddevice.py)
* [pywin32 COM initialization](https://github.com/mhammond/pywin32/blob/main/com/win32com/src/PythonCOM.cpp)

## Validation limits

Numerical and lifecycle regression tests use simulated devices or local socket
pairs. Physical UHD, BIOPAC, PortAudio playback/capture, Windows COM and native Tk
prompt behavior were not exercised. TCP listener integration tests are restricted
by this environment's localhost binding permission; they require a normal local
or CI environment for complete verification.
