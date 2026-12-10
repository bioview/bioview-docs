"""Render actual Qt widgets offscreen with synthetic data, without opening hardware."""

import json
import os
import queue
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_SCALE_FACTOR", "1")
DOCS = Path(__file__).resolve().parents[1]
SOURCE = DOCS.parent / "bioview" / "src"
sys.path.insert(0, str(SOURCE))

import numpy as np
from bioview.configurator import DeviceConfigDialog, DeviceListPanel
from bioview.editor import BviEditor
from bioview.formats import open_bvr
from bioview.monitor import BioViewMonitor
from bioview.server.common.save import BvrWriter
from bioview.server_app import ServerWindow
from bioview.ui.config_prompt import ConfigurationPrompt
from bioview.ui.stage_dialog import PipelineDialog, devices_of
from bioview.ui.theme import apply_theme
from bioview.viewer import BioViewViewer
from PyQt6.QtCore import QEventLoop, QPoint, QSettings, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from bioview import ClientStatus, DataSource, DeviceStatus

OUTPUT = DOCS / "bioview-docs" / "assets" / "screenshots"
OUTPUT.mkdir(parents=True, exist_ok=True)
scratch = tempfile.TemporaryDirectory(prefix="bioview-docs-capture-")
WORK = Path(scratch.name)
QSettings.setDefaultFormat(QSettings.Format.IniFormat)
QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(WORK))
app = QApplication([])
app.setQuitOnLastWindowClosed(False)
app.setFont(QFont("Arial", 12))
apply_theme("light")
captured = []


def settle(milliseconds=100):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def capture(widget, name, size=None):
    if size:
        widget.resize(*size)
    widget.show()
    settle()
    target = OUTPUT / f"{name}.png"
    if not widget.grab().save(str(target)):
        raise RuntimeError(f"Could not save {target}")
    captured.append(name)
    print(f"Captured {name}", flush=True)


configuration = {
    "Experiment": {
        "type": "EXPERIMENT",
        "enable_save": False,
        "save_dir": "recordings",
        "file_name": "first_session.bvr",
        "display_sources": ["MIC: Audio"],
        "routines": [
            {
                "label": "Rest",
                "duration": "30s",
                "instruction": {
                    "type": "text",
                    "file": "instructions.txt",
                    "per_line_duration": "10s",
                },
            }
        ],
    },
    "MIC": {"type": "MICROPHONE", "device": "default", "labels": ["Audio"]},
}
config_path = WORK / "first_session.bvi"
config_path.write_text(json.dumps(configuration, indent=4))
(WORK / "instructions.txt").write_text(
    "Sit comfortably.\nBreathe normally.\nRemain still.\n"
)

editor = BviEditor(config_path)
capture(editor, "editor-overview", (1120, 740))
editor._rebuild(select=("block", "MIC"))
editor.add_block_menu.popup(QPoint(40, 40))
capture(editor.add_block_menu, "editor-add-block")
editor.add_block_menu.hide()
editor._rebuild(select=("item", "Experiment", "routines", 0))
capture(editor, "editor-routine", (1120, 740))
editor.open_path(DOCS / "bioview-docs" / "examples" / "cw_radar_single_b210.bvi")
rf = next(key for key, block in editor.config.items() if block.get("type") == "USRP")
radio = next(iter(editor.config[rf]["hardware"]))
editor._rebuild(select=("item", rf, "hardware", radio))
capture(editor, "editor-radio", (1120, 740))
editor.hide()

prompt = ConfigurationPrompt()
prompt._adopt(config_path)
capture(prompt, "monitor-config-prompt", (960, 650))
prompt.hide()

monitor = BioViewMonitor(
    config_path,
    autodiscover=False,
    autoconnect=False,
    control_port=58998,
    data_port=58999,
)
# Stop the idle client before illustrating UI state; no server is connected.
monitor.client.stop_client()
monitor.status_bar.clear_activity()
monitor.status_bar._set_summary(ClientStatus.SERVER_CONNECTED)
monitor.status_bar.update_device_status("MIC", DeviceStatus.CONNECTED)
monitor.command_bar.update_button_states(ClientStatus.DEVICES_CONNECTED)
monitor.handle_grid_layout_change(1, 1)
monitor.settings_panel.set_grid_size(1, 1)
capture(monitor, "monitor-initialize", (1180, 780))
source = DataSource("MIC", 0, "Audio", display_rate=16000)
monitor.populate_plot_grid_sources([source])
fs = 16000
t = np.arange(fs * 10) / fs
samples = (
    0.18 * np.sin(2 * np.pi * 220 * t) * (0.55 + 0.45 * np.sin(2 * np.pi * 1.2 * t))
)
monitor.on_data_received(samples.reshape(1, -1), [source])
monitor.command_bar.update_button_states(ClientStatus.STREAMING)
monitor.status_bar.update_device_status("MIC", DeviceStatus.STREAMING)
capture(monitor, "monitor-overview", (1180, 780))
capture(monitor.settings_panel.experiment_panel, "monitor-plot-sources")
capture(monitor.settings_panel, "monitor-device-panel")
monitor.command_bar.update_button_states(ClientStatus.DEVICES_CONNECTED)
monitor.command_bar.save_checkbox.setChecked(True)
monitor.command_bar.update_button_states(ClientStatus.STREAMING)
capture(monitor, "monitor-recording", (1180, 780))
monitor._open_config_editor()
capture(monitor._config_editor, "monitor-configure", (980, 650))
monitor._config_editor.hide()
capture(monitor.command_bar, "monitor-routine")
monitor.status_bar.open_server_flyout()
capture(monitor.status_bar.server_flyout, "monitor-server-panel")
monitor.status_bar.server_flyout.hide()
monitor.on_statistics_requested()
capture(monitor._statistics_dialog, "monitor-statistics", (850, 600))
monitor._statistics_dialog.hide()
monitor.hide()

# Use the actual writer/reader to construct a synthetic demonstration recording.
recording_path = WORK / "synthetic_audio.bvr"
writer = BvrWriter(
    recording_path,
    queue.Queue(),
    [
        {
            "device_id": "MIC",
            "fs": fs,
            "n_rows": 1,
            "dtype": "float64",
            "sources": [source.to_dict()],
        },
    ],
)
t0 = 1760000000.0
writer.open(t0)
for start in range(0, len(samples), fs):
    writer._append(
        {
            "device_id": "MIC",
            "data": samples[start : start + fs].reshape(1, -1),
            "sample_idx": start,
            "t_wall": t0 + start / fs,
        }
    )
writer.record_annotation("Instruction begins", t0 + 3)
writer.end_at(t0 + 10)
writer.cleanup()
viewer = BioViewViewer()
viewer._on_open_finished(open_bvr(recording_path))
viewer.on_grid_layout_changed(1, 1)
settle(500)
capture(viewer, "viewer-overview", (1480, 920))
chain = PipelineDialog(
    viewer.pipeline, parent=viewer, devices=devices_of(viewer.recording)
)
capture(chain, "viewer-preprocessing", (860, 660))
chain.hide()


def capture_export():
    box = app.activeModalWidget()
    if box is None:
        raise RuntimeError("Export dialog was not shown")
    capture(box, "viewer-export")
    box.reject()


QTimer.singleShot(100, capture_export)
viewer._ask_export_scope(
    [
        viewer.plot_grid.plot_for(source)
        for source in viewer.plot_grid.sources
        if viewer.plot_grid.plot_for(source) is not None
    ]
)
viewer.close()

device = {
    "name": "ChestRadar",
    "serial": "SIM-DEMO",
    "device_type": "usrp",
    "type": "usrp",
    "product": "B210",
}
properties = {"name": {"display_name": "Name", "value": "ChestRadar", "max_length": 32}}
devices = DeviceListPanel()
devices.update_devices(
    [
        device,
        {
            "name": "Simulated Microphone",
            "device_type": "microphone",
            "type": "microphone",
            "serial": "portaudio:0",
        },
    ],
    {"usrp": {"available": True, "editable_properties": properties}},
)
devices.device_list.setCurrentRow(0)
capture(devices, "configurator-devices", (800, 400))
devices.hide()
rename = DeviceConfigDialog(device, properties)
capture(rename, "configurator-rename", (540, 250))
rename.hide()

server = ServerWindow(control_port=58998, data_port=58999)
server._poll.stop()
# Show the default configuration, without starting a listener or child process.
server.control_port_spin.setValue(8998)
server.data_port_spin.setValue(8999)
capture(server, "server-app", (760, 600))
server.hide()

manifest = {
    "source": "Current bioview working tree; actual Qt widgets rendered offscreen",
    "signals": "Synthetic audio; illustrated status does not represent a hardware session",
    "hardware_used": False,
    "files": [f"{name}.png" for name in captured],
}
(OUTPUT / "capture-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(
    f"Captured {len(captured)} screenshots; no hardware or server was started.",
    flush=True,
)
app.quit()
scratch.cleanup()
