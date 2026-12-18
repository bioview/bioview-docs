"""Build the documentation's editable HTML/SVG figures using only the standard library."""

from html import escape
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "bioview-docs" / "includes" / "diagrams"


def node(title, symbol="", body="", tone="", label=""):
    return (
        f'<div class="bv-node {tone}">'
        + (f'<span class="bv-label">{label}</span>' if label else "")
        + f"<strong>{title}</strong>"
        + (f"<code>{escape(symbol)}</code>" if symbol else "")
        + (f"<p>{body}</p>" if body else "")
        + "</div>"
    )


def flow(label, tone=""):
    return f'<div class="bv-flow {tone}"><span aria-hidden="true">↓</span>{label}</div>'


def boundary(label):
    return f'<div class="bv-boundary">{label}</div>'


def queue(name, depth, policy, tone):
    return (
        f'<div class="bv-queue {tone}"><strong>{name}</strong>'
        f"<span>{depth} chunks</span><small>{policy}</small></div>"
    )


def steps(items):
    return (
        '<ol class="bv-steps">'
        + "".join(f"<li>{node(*item)}</li>" for item in items)
        + "</ol>"
    )


def figure(name, title, content, caption):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / f"{name}.html").write_text(
        f'<figure class="bv-figure" aria-label="{escape(title)}">\n'
        f'<div class="bv-figure-title">{title}</div>\n'
        f'<div class="bv-diagram">{content}</div>\n'
        f"<figcaption>{caption}</figcaption>\n</figure>\n"
    )


def svg(width, height, description, content):
    return (
        '<div class="bv-svg-scroll" role="region" tabindex="0" '
        'aria-label="Diagram; scroll horizontally on narrow screens">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img">'
        f"<title>{escape(description)}</title>{content}</svg></div>"
    )


def text(x, y, value, cls="", anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{escape(value)}</text>'


def rect(x, y, width, height, cls="", radius=10):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" class="{cls}"/>'


def line(x1, y1, x2, y2, cls="", dashed=False):
    dash = ' stroke-dasharray="5 5"' if dashed else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}"{dash}/>'


def arrow(x1, y1, x2, y2, cls="", dashed=False):
    # These diagrams use only horizontal or vertical arrows.
    if y1 == y2:
        back = -7 if x2 > x1 else 7
        head = f"{x2 + back},{y2 - 4} {x2},{y2} {x2 + back},{y2 + 4}"
    else:
        back = -7 if y2 > y1 else 7
        head = f"{x2 - 4},{y2 + back} {x2},{y2} {x2 + 4},{y2 + back}"
    return (
        line(x1, y1, x2, y2, cls, dashed) + f'<polyline points="{head}" class="{cls}"/>'
    )


def block(x, y, width, title, detail, tone="bv-svg-soft"):
    return (
        rect(x, y, width, 61, tone, radius=5)
        + text(x + 12, y + 25, title, "bv-svg-heading")
        + text(x + 12, y + 46, detail, "bv-svg-small")
    )


control = (
    text(10, 22, "(a) Acquisition control", "bv-svg-heading")
    + block(10, 45, 158, "Monitor", "Operator commands")
    + arrow(168, 75, 232, 75, "bv-control")
    + block(234, 45, 166, "Server", "Session state")
    + arrow(400, 75, 465, 75, "bv-control")
    + block(467, 45, 197, "Device backend", "One process per group")
    + text(201, 130, "TCP 8998", "bv-svg-small", "middle")
    + text(434, 130, "Queue", "bv-svg-small", "middle")
)
samples = (
    text(10, 182, "(b) Where samples go", "bv-svg-heading")
    + block(10, 238, 158, "Device backend", "Acquired samples")
    + line(168, 268, 196, 268, "bv-control")
    + line(196, 225, 196, 310, "bv-control")
    + arrow(196, 225, 232, 225, "bv-save")
    + arrow(196, 310, 232, 310, "bv-display")
    + block(234, 195, 166, "File writer", "Server process", "bv-svg-save")
    + block(234, 280, 166, "Display sender", "Server process", "bv-svg-display")
    + arrow(400, 225, 465, 225, "bv-save")
    + arrow(400, 310, 465, 310, "bv-display")
    + block(467, 195, 197, "Recording (.bvr)", "Disk on the server", "bv-svg-save")
    + block(467, 280, 197, "Monitor plots", "TCP 8999", "bv-svg-display")
)
figure(
    "ownership",
    "Acquisition across process boundaries",
    svg(678, 354, "The Monitor controls device backends through the server. "
        "The server writes save samples to disk and forwards display samples to the Monitor.",
        control + samples),
    "A device group can contain several radios. Each group supplies its own stream. "
    "A second Monitor connected to the server can select different plots from the same acquisition.",
)

instruments = (
    rect(22, 18, 184, 58, "bv-svg-soft", 7)
    + rect(35, 39, 40, 18, "", 3)
    + line(40, 39, 40, 30, "bv-control")
    + line(69, 39, 69, 30, "bv-control")
    + '<circle cx="44" cy="48" r="2" fill="currentColor"/>'
    + text(91, 53, "Instrument A", "bv-svg-heading")
    + rect(248, 18, 184, 58, "bv-svg-soft", 7)
    + rect(261, 37, 39, 21, "", 3)
    + '<polyline class="bv-control" points="265,48 274,48 278,42 282,53 287,46 296,46"/>'
    + text(314, 53, "Instrument B", "bv-svg-heading")
    + rect(474, 18, 184, 58, "bv-svg-soft", 7)
    + rect(496, 31, 12, 22, "", 6)
    + '<path d="M491 44v3a11 11 0 0 0 22 0v-3m-11 14v7m-7 0h14" '
    'fill="none" stroke="currentColor" stroke-width="2"/>'
    + text(528, 53, "Instrument C", "bv-svg-heading")
)
acquisition_pc = (
    line(114, 76, 114, 107, "bv-save")
    + line(340, 76, 340, 107, "bv-save")
    + line(566, 76, 566, 107, "bv-save")
    + line(114, 107, 566, 107, "bv-save")
    + arrow(340, 107, 340, 136, "bv-save")
    + rect(255, 140, 170, 45, "bv-svg-save", 8)
    + '<circle cx="273" cy="162" r="3" fill="var(--bv-save)"/>'
    + line(387, 162, 399, 162, "bv-save")
    + line(404, 162, 416, 162, "bv-save")
    + text(340, 166, "Server", "bv-svg-heading", "middle")
    + text(340, 207, "Acquisition computer", "bv-svg-small", "middle")
)
figure(
    "acquisition-server",
    "Instruments connected to the acquisition computer",
    svg(
        680, 220,
        "Three instruments connect to a computer running the acquisition server. "
        "The server acquires samples through the instruments' backends.",
        instruments + acquisition_pc,
    ),
    "Each configured group runs through its own backend process. The server gathers "
    "their save streams into one .bvr on the acquisition computer.",
)

client_endpoints = (
    rect(8, 8, 159, 249, "bv-svg-soft")
    + text(87, 34, "Acquisition server", "bv-svg-heading", "middle")
    + block(19, 64, 137, "Control", "Device state", "")
    + block(19, 171, 137, "Data sender", "Sample frames", "")
    + rect(291, 8, 191, 249, "bv-svg-soft")
    + text(386, 34, "Acquisition client", "bv-svg-heading", "middle")
    + block(302, 64, 169, "Client", "Discovery and control", "")
    + block(302, 171, 169, "DataStreamer", "Read and decode", "bv-svg-display")
    + rect(568, 8, 166, 249, "bv-svg-soft")
    + text(651, 34, "Monitor", "bv-svg-heading", "middle")
    + rect(579, 64, 144, 61, "", 5)
    + text(651, 89, "Controls", "bv-svg-heading", "middle")
    + text(651, 110, "Initialize · Start · Stop", "bv-svg-small", "middle")
    + rect(579, 171, 144, 73, "", 5)
    + text(592, 194, "Live plots", "bv-svg-heading")
    + line(592, 232, 710, 232)
    + '<polyline class="bv-display" points="592,220 603,220 611,215 618,220 '
    '629,220 638,203 647,228 657,220 670,220 677,214 685,220 710,220"/>'
)
client_connections = (
    text(229, 58, "TCP 8998", "bv-svg-heading", "middle")
    + text(229, 84, "Commands", "bv-svg-small", "middle")
    + arrow(302, 94, 156, 94, "bv-control")
    + arrow(156, 112, 302, 112, "bv-control")
    + text(229, 134, "Replies and status", "bv-svg-small", "middle")
    + arrow(579, 94, 471, 94, "bv-control")
    + arrow(471, 112, 579, 112, "bv-control")
    + text(229, 190, "TCP 8999", "bv-svg-heading", "middle")
    + arrow(156, 209, 302, 209, "bv-display")
    + text(525, 190, "Qt signal", "bv-svg-small", "middle")
    + arrow(471, 209, 579, 209, "bv-display")
)
figure(
    "acquisition-client",
    "From Monitor controls to live plots",
    svg(
        742, 265,
        "The Monitor sends commands through Client to the acquisition server and "
        "receives replies and status on the same TCP control connection, port 8998 "
        "by default. The server sends display frames over a separate TCP connection, "
        "port 8999 by default. DataStreamer decodes the frames and the client "
        "forwards the samples and source labels to the Monitor through a Qt signal.",
        client_endpoints + client_connections,
    ),
    "Top: commands travel to the server, and replies and status come back. "
    "Bottom: the separate display socket carries frames to DataStreamer. "
    "The client forwards decoded samples and source labels to the Monitor.",
)

# Example follows the two IF tones in the radio setup guide.
spectrum = (
    text(12, 24, "(a) Two transmitters, one receiver", "bv-svg-heading")
    + text(12, 55, "Received level", "bv-svg-small")
    + line(38, 70, 38, 165)
    + arrow(38, 165, 312, 165)
    + line(146, 165, 146, 83, "bv-control")
    + line(224, 165, 224, 105, "bv-display")
    + text(146, 74, "Tx1", anchor="middle")
    + text(224, 96, "Tx2", anchor="middle")
    + text(146, 185, "100", "bv-svg-small", "middle")
    + text(224, 185, "150", "bv-svg-small", "middle")
    + text(175, 213, "Offset from carrier (kHz)", "bv-svg-small", "middle")
)
demodulation = (
    text(345, 24, "(b) Recover the Tx1–Rx1 signal", "bv-svg-heading")
    + block(346, 43, 302, "Filter and downconvert", "Select the 100 kHz tone and shift to DC.")
    + arrow(498, 104, 498, 127, "bv-control")
    + block(346, 129, 302, "Average complex samples", "100 input samples per saved sample.")
    + arrow(498, 190, 498, 213, "bv-save")
    + block(346, 215, 302, "Amplitude and phase", "10 kHz saved for a 1 MHz input.", "bv-svg-save")
)
figure(
    "cw-signal",
    "Separating continuous-wave radar channels",
    svg(664, 285, "Two transmitted tones appear at distinct frequency offsets on one receiver. "
        "Filtering and downconversion recover each transmitter–receiver pair.",
        spectrum + demodulation),
    "Illustrative spectrum for the two offsets in the configuration above. "
    "The receiver processes Tx2 at 150 kHz in the same way. Peak heights are schematic.",
)

save = boundary("Backend process") + queue(
    "Save queue", 64, "Wait briefly; then drop new", "bv-save"
)
save += flow("Chunks + sample indices + timestamps", "bv-save")
save += node("Save forwarder", "SaveForwarder", tone="bv-save")
save += boundary("Cross process → server")
save += queue("Shared save queue", 256, "Wait up to 1 s; then drop new", "bv-save")
save += flow("Every device's saved stream", "bv-save")
save += node(
    "Recording writer",
    "BvrWriter → session.bvr",
    "Trim samples to the recording window and preserve detected gaps.",
    "bv-save",
)
save += (
    '<p class="bv-rate">USRP defaults: 1 MHz ÷ 100 = <strong>10 kHz saved</strong></p>'
)
display = boundary("Backend process") + queue(
    "Display queue", 16, "Evict oldest when full", "bv-display"
)
display += flow("Samples + ordered source descriptors", "bv-display")
display += node("Display worker", "DisplayWorker", tone="bv-display")
display += boundary("Cross process → server")
display += queue("Shared data queue", 32, "Evict oldest when full", "bv-display")
display += flow("Send to every connected client", "bv-display")
display += node("Data sender", "Server._data_handler → TCP 8999", tone="bv-display")
display += boundary("Cross network → window process")
display += node(
    "Live plots",
    "DataStreamer → PlotGrid",
    "The Monitor selects which received sources are displayed.",
    "bv-display",
)
display += (
    '<p class="bv-rate">USRP defaults: 10 kHz ÷ 10 = <strong>1 kHz display</strong></p>'
)
figure(
    "streaming",
    "One acquisition, two paths",
    node(
        "Acquisition / processing",
        "AcquisitionWorker.deliver(save_item, display_data)",
        "Deliver each chunk to independent recording and display queues.",
    )
    + '<div class="bv-columns"><div><h3 class="bv-save">Save path → recording</h3>'
    + save
    + '</div><div><h3 class="bv-display">Display path → live plots</h3>'
    + display
    + "</div></div>",
    "Queue depths are in chunks, not samples. The rate example is for USRP; "
    "BIOPAC and microphones have different display behavior. Display decimation does not change the saved rate.",
)

launch_routing = (
    block(12, 102, 142, "Open BioView", "File, app or terminal")
    + arrow(154, 132, 205, 132, "bv-control")
    + block(207, 102, 177, "Launcher", "Resolve the app role")
    + line(384, 132, 415, 132, "bv-control")
    + line(415, 43, 415, 222, "bv-control")
    + arrow(415, 43, 449, 43, "bv-control")
    + arrow(415, 132, 449, 132, "bv-display")
    + arrow(415, 222, 449, 222, "bv-save")
    + block(451, 12, 216, "Monitor or Configurator", "Find or start a local server")
    + block(451, 102, 216, "Open without a server", "Viewer, Editor, Bug Reporter", "bv-svg-display")
    + block(451, 192, 216, "Server or Server app", "Run or manage the server", "bv-svg-save")
)
figure(
    "launch-routing",
    "How BioView chooses what to open",
    svg(
        679, 265,
        "The launcher resolves the app role from the command or file. Monitor and "
        "Configurator need a local server. Viewer, Editor and Bug Reporter open "
        "without one. Server roles run or manage the server.",
        launch_routing,
    ),
    "Without an explicit role, opening a .bvi selects the Monitor, opening a .bvr "
    "selects the Viewer, and opening BioView without a file selects the Monitor.",
)

figure(
    "start-streaming",
    "What happens when you press Start",
    steps(
        [
            (
                "Request streaming",
                "Monitor → START_STREAMING → Server",
                "Devices must already be initialized.",
            ),
            (
                "Prepare the recording writer",
                "Server._open_recording",
                "When saving is enabled, choose the path and collect the device metadata.",
            ),
            (
                "Resume every group concurrently",
                "_on_every_backend → start_streaming",
                "If a group fails, stop the groups that started and close the prepared writer.",
            ),
            (
                "Set the common start",
                "_trigger_recording → BvrWriter.open(t0)",
                "After all groups start, open the file and trim samples before t0.",
            ),
            (
                "Report the outcome",
                "SUCCESS {recording, warnings}",
                "Send the path when a writer exists. Recording warnings can accompany successful streaming.",
            ),
        ]
    ),
    "Without saving, the recording steps are skipped. Starting groups concurrently does not give their devices a shared sampling clock.",
)

figure(
    "study-workflow",
    "Prepare → record → review",
    '<div class="bv-columns bv-three">'
    + node(
        "Prepare",
        body="Specify devices and acquisition parameters in the BVI Editor. Save <strong>study.bvi</strong>.",
        label="1",
    )
    + node(
        "Record",
        body="Load the configuration in the Monitor. Initialize devices, inspect the signals and record <strong>session.bvr</strong>.",
        label="2",
    )
    + node(
        "Review",
        body="Inspect and process the recording in the Viewer. Export a processed copy or CSV for analysis.",
        label="3",
    )
    + "</div>",
    "The server writes the recording when you record in the Monitor. "
    "Use the Configurator to find and name devices before preparing the study.",
)

remote_monitor = (
    rect(8, 8, 208, 288, "bv-svg-soft")
    + text(112, 37, "Your computer", "bv-svg-heading", "middle")
    + rect(32, 110, 160, 110, "", 6)
    + text(112, 134, "BioView Monitor", "bv-svg-small", "middle")
    + rect(45, 146, 134, 57, "bv-svg-display", 4)
    + line(56, 192, 168, 192)
    + '<polyline class="bv-display" points="56,181 68,180 75,175 82,181 '
    '91,181 101,161 109,186 119,181 132,179 140,174 148,183 168,180"/>'
    + line(23, 222, 201, 222, "bv-control")
)
remote_server = (
    rect(464, 8, 208, 288, "bv-svg-soft")
    + text(568, 37, "Acquisition computer", "bv-svg-heading", "middle")
    + rect(543, 60, 50, 24, "", 4)
    + line(550, 60, 550, 52, "bv-control")
    + line(586, 60, 586, 52, "bv-control")
    + '<polyline class="bv-control" points="550,73 559,73 564,66 569,78 575,71 586,71"/>'
    + text(568, 104, "Attached instruments", "bv-svg-small", "middle")
    + arrow(568, 112, 568, 135, "bv-control")
    + rect(490, 140, 156, 75, "", 6)
    + text(568, 170, "BioView Server", "bv-svg-small", "middle")
    + line(506, 181, 630, 181)
    + '<circle cx="511" cy="195" r="3" fill="var(--bv-control)"/>'
    + line(605, 196, 614, 196, "bv-control")
    + line(620, 196, 629, 196, "bv-control")
    + arrow(568, 215, 568, 242, "bv-save")
    + rect(490, 247, 156, 36, "bv-svg-save", 5)
    + '<polyline class="bv-save" points="511,255 521,255 526,260 526,275 '
    '511,275 511,255 521,255 521,260 526,260"/>'
    + text(537, 270, "Recording (.bvr)", "bv-svg-small")
)
remote_network = (
    text(341, 142, "Commands and replies", "bv-svg-heading", "middle")
    + arrow(193, 153, 489, 153, "bv-control")
    + '<polyline class="bv-control" points="200,149 193,153 200,157"/>'
    + text(341, 172, "TCP 8998", "bv-svg-small", "middle")
    + text(341, 195, "Live plot samples", "bv-svg-heading", "middle")
    + arrow(489, 206, 193, 206, "bv-display")
    + text(341, 225, "TCP 8999", "bv-svg-small", "middle")
)
figure(
    "remote",
    "What travels between the two computers",
    svg(
        680,
        304,
        "The Monitor on your computer sends commands to the acquisition server and "
        "receives replies on TCP 8998. The server sends live plot samples on TCP 8999. "
        "The instruments are connected to the acquisition computer, where the server "
        "writes the recording to a .bvr file.",
        remote_monitor + remote_server + remote_network,
    ),
    "The diagram shows the default ports. Look for the .bvr file on the acquisition "
    "computer when the run ends.",
)

timeline = text(
    18, 26, "Different startup times; one requested recording window", "bv-svg-heading"
)
timeline += rect(250, 52, 310, 214, "bv-svg-soft")
timeline += text(266, 76, "Samples kept inside the window", "bv-svg-small")
timeline += text(112, 102, "Trim before t0", "bv-svg-small")
for y, label, start in [
    (140, "USRP", 100),
    (200, "BIOPAC", 170),
    (250, "Microphone", 140),
]:
    timeline += text(18, y + 5, label)
    timeline += line(start, y, 250, y, "bv-control", True)
    timeline += line(250, y, 560, y, "bv-display")
    timeline += line(560, y, 660, y, "bv-control", True)
timeline += line(250, 44, 250, 278, "bv-save", True)
timeline += line(560, 44, 560, 278, "bv-save", True)
timeline += text(250, 306, "t0: all groups started", anchor="middle")
timeline += text(560, 306, "Common end", anchor="middle")
timeline += arrow(98, 330, 665, 330)
timeline += text(665, 355, "time →", "bv-svg-small", "end")
figure(
    "recording-window",
    "A common window, not a common clock",
    svg(
        700,
        370,
        "Devices start at different times. Samples before t0 and after the common end are trimmed; each device retains its own sample clock.",
        timeline,
    ),
    "Schematic, not measured timing. Actual first samples lie on each device's sampling grid. "
    "Missing chunks remain gaps; a device that stops delivering may end before the requested end.",
)

matrix = text(
    18, 28, "Local channels → global indices → measurement pairs", "bv-svg-heading"
)
matrix += rect(18, 52, 304, 104, "bv-svg-soft") + text(
    34, 78, "MyB210_4", "bv-svg-heading"
)
matrix += text(34, 109, "Local Tx 0, 1 → global Tx 0, 1") + text(
    34, 137, "Local Rx 0, 1 → global Rx 0, 1"
)
matrix += rect(342, 52, 340, 104, "bv-svg-soft") + text(
    358, 78, "MyB210_7", "bv-svg-heading"
)
matrix += text(358, 109, "Local Tx 0 → global Tx 2") + text(
    358, 137, "Local Rx 0, 1 → global Rx 2, 3"
)
matrix += text(18, 193, "full_nxn example · no DPIC injection channels", "bv-svg-small")
for col in range(4):
    matrix += text(204 + col * 132, 227, f"Global Rx {col}", anchor="middle")
for row in range(3):
    matrix += text(18, 272 + row * 58, f"Global Tx {row}")
    for col in range(4):
        x, y = 144 + col * 132, 244 + row * 58
        matrix += rect(x, y, 120, 46, "bv-svg-display")
        matrix += text(x + 60, y + 29, f"Tx{row + 1}Rx{col + 1}", anchor="middle")
figure(
    "channel-map",
    "From radio channels to source labels",
    svg(
        700,
        432,
        "The first radio supplies global Tx 0 and 1 and Rx 0 and 1. The second supplies Tx 2 and Rx 2 and 3. Their full cross product produces twelve measurement sources.",
        matrix,
    ),
    "Configuration indices are zero-based. Source labels use one-based positions in the measurement set. "
    "Reserving injection channels changes that set; labels are not global indices.",
)

waveform_rows = (
    text(14, 41, "CW", "bv-svg-heading")
    + text(14, 59, "Fixed IF", "bv-svg-small")
    + line(185, 47, 576, 47, "bv-control")
    + text(14, 107, "FMCW", "bv-svg-heading")
    + text(14, 125, "Swept IF", "bv-svg-small")
    + line(185, 122, 335, 88, "bv-control")
    + line(385, 122, 535, 88, "bv-control")
    + text(360, 110, "Idle", "bv-svg-small", "middle")
    + text(14, 174, "Pulsed Doppler", "bv-svg-heading")
    + text(14, 192, "Gated IF", "bv-svg-small")
    + line(185, 180, 220, 180, "bv-control")
    + line(355, 180, 390, 180, "bv-control")
    + line(525, 180, 560, 180, "bv-control")
    + arrow(185, 218, 635, 218)
    + text(635, 241, "Time", "bv-svg-small", "end")
)
figure(
    "usrp-waveforms",
    "What the transmitter sends",
    svg(
        660, 250,
        "Three rows show frequency over time during transmission. CW holds a "
        "constant intermediate frequency, FMCW repeats an upward sweep with an "
        "idle interval, and pulsed Doppler gates a fixed intermediate frequency.",
        waveform_rows,
    ),
    "Each line marks an active transmit interval. Pulse widths and spacing are illustrative.",
)

calibration_bursts = (
    text(16, 26, "Modulation envelope", "bv-svg-heading")
    + line(22, 88, 632, 88, "bv-display", True)
    + '<polyline class="bv-control" points="52,108 72,68 92,108 112,68 132,108 '
    '152,68 172,108 172,88 352,88 352,108 372,68 392,108 412,68 432,108 452,68 '
    '472,108 472,88 600,88"/>'
    + line(52, 113, 52, 163)
    + line(172, 113, 172, 135)
    + line(352, 113, 352, 163)
    + arrow(52, 128, 172, 128, "bv-control")
    + text(112, 148, "Burst duration", "bv-svg-small", "middle")
    + arrow(52, 160, 352, 160, "bv-save")
    + text(202, 181, "Packet spacing (start to start)", "bv-svg-small", "middle")
    + text(262, 75, "Unmodulated carrier", "bv-svg-small", "middle")
)
figure(
    "usrp-calibration",
    "Calibration is a burst on top of the transmit waveform",
    svg(
        660, 194,
        "Three triangular pulses form a burst. The modulation returns to zero "
        "between bursts. Packet spacing is measured from one burst start to the next.",
        calibration_bursts,
    ),
    "The envelope returns to zero between bursts. The underlying transmit mode determines what is on air during that interval.",
)

dpic = rect(16, 36, 190, 70, "bv-svg-control")
dpic += text(32, 64, "Measurement Tx", "bv-svg-heading") + text(
    32, 88, "Same IF tone", "bv-svg-small"
)
dpic += rect(16, 196, 190, 70, "bv-svg-save")
dpic += text(32, 224, "Injection Tx", "bv-svg-heading") + text(
    32, 248, "Adjust phase + amplitude", "bv-svg-small"
)
dpic += arrow(206, 72, 480, 72, "bv-control") + text(
    266, 56, "Direct path d", "bv-svg-small"
)
dpic += arrow(206, 230, 402, 230, "bv-save") + line(402, 230, 402, 124, "bv-save")
dpic += arrow(402, 124, 480, 124, "bv-save") + text(
    244, 211, "Cancellation h × w", "bv-svg-small"
)
dpic += rect(480, 36, 204, 128, "bv-svg-soft")
dpic += text(496, 66, "Measurement Rx", "bv-svg-heading") + text(
    496, 102, "Residual: d + h × w"
)
dpic += text(496, 138, "Minimize its magnitude", "bv-svg-small")
figure(
    "dpic-model",
    "Reduce the direct path at the receiver",
    svg(
        700,
        300,
        "A measurement transmitter's direct path and a weighted cancellation signal from a second transmitter combine at the measurement receiver.",
        dpic,
    ),
    "Schematic of the cancellation paths; the target-reflection path is omitted. "
    "The injection tone must match the measurement IF and remain locked to the receiver's clock.",
)

figure(
    "dpic-search",
    "Four sweeps, coarse to fine",
    steps(
        [
            (
                "Coarse phase",
                "0–360° · 6° step",
                "Find a phase bracket at probe amplitude 0.1.",
            ),
            (
                "Coarse amplitude",
                "0–1 · 0.05 step",
                "Hold the coarse phase winner and search amplitude.",
            ),
            ("Fine phase", "±6° · 0.2° step", "Search around the coarse phase winner."),
            (
                "Fine amplitude",
                "±0.05 · 0.001 step",
                "Search around the coarse amplitude winner.",
            ),
        ]
    ),
    "Each point waits for fresh receiver data after the setting change. "
    "If the time budget expires, keep the best measured point and report a truncated search.",
)

figure(
    "bvr-layout",
    "A recording grows by appending device records",
    steps(
        [
            (
                "File header",
                "BVR3 · header length · JSON",
                "Define t0, device rates, source order, and initial configuration.",
            ),
            (
                "Interleaved device records",
                "24-byte record header + sample block",
                "Each record belongs to one device. Different devices keep their own rates.",
            ),
            (
                "Final metadata",
                "JSON trailer · trailer length · BVRMETA1",
                "At close, write device tallies, gaps, event markers, and setting changes.",
            ),
        ]
    )
    + '<div class="bv-records"><span class="bv-display">USRP chunk</span><span class="bv-save">BIOPAC chunk</span>'
    '<span class="bv-display">USRP chunk</span><span class="bv-control">Audio chunk</span><span>…</span></div>',
    "Record order follows arrival, not a single shared sample rate. A reader locates the trailer from the end-of-file magic and length.",
)

schema = rect(230, 18, 240, 66, "bv-svg-control") + text(
    350, 47, "BlockSchema", "bv-svg-heading", "middle"
)
schema += text(350, 70, "One configuration block", "bv-svg-small", "middle")
schema += line(350, 84, 350, 104) + line(150, 104, 550, 104)
schema += arrow(150, 104, 150, 130) + arrow(550, 104, 550, 130)
schema += rect(30, 130, 240, 66, "bv-svg-soft") + text(
    150, 160, "Section", "bv-svg-heading", "middle"
)
schema += text(150, 183, "Groups related settings", "bv-svg-small", "middle")
schema += rect(430, 130, 240, 66, "bv-svg-soft") + text(
    550, 160, "Collection", "bv-svg-heading", "middle"
)
schema += text(550, 183, "Repeatable entries", "bv-svg-small", "middle")
schema += arrow(550, 196, 550, 234)
schema += rect(430, 234, 240, 56, "bv-svg-soft") + text(
    550, 268, "Sections per entry", anchor="middle"
)
schema += line(150, 196, 150, 312) + line(550, 290, 550, 312) + line(150, 312, 550, 312)
schema += arrow(350, 312, 350, 336)
schema += rect(230, 336, 240, 72, "bv-svg-display") + text(
    350, 367, "Setting", "bv-svg-heading", "middle"
)
schema += text(350, 392, "Type · default · validation", "bv-svg-small", "middle")
figure(
    "schema",
    "The schema supplies structure and input rules",
    svg(
        700,
        430,
        "A BlockSchema contains Sections and Collections. Collections contain Sections for each entry. Sections contain Settings defining types, defaults, and validation.",
        schema,
    ),
    "A collection repeats sections for radios, routines, or channel-map entries. "
    "Field details are listed below rather than packed into the diagram.",
)

figure(
    "editor",
    "Read → edit → validate → save",
    steps(
        [
            (
                "Load the configuration",
                "json.loads → config: dict",
                "Retain the configuration as a dictionary, including unrecognized values.",
            ),
            (
                "Select a block or entry",
                "QTreeWidget → SettingsForm",
                "The schema determines which setting rows to show.",
            ),
            (
                "Commit or reset a setting",
                "parse_setting → set_path / del_path",
                "Commit validated values to the dictionary. Reset removes the corresponding key.",
            ),
            (
                "Check the whole file",
                "validation.problems(config)",
                "Report unresolved configuration issues in Needs attention.",
            ),
            (
                "Save the JSON",
                "dumps_bvi → write_configuration_text",
                "Write normalized JSON and retain a .bvi.bak copy of the previous file.",
            ),
        ]
    ),
    "Validation also runs while typing and before each value is committed. Saving preserves unknown JSON values, not their original formatting.",
)

pipeline_stages = [
    ("Repair", "Unwrap phase and repair spikes"),
    ("Detrend", "Remove the baseline"),
    ("Mains", "Remove selected mains harmonics"),
    ("Filter", "Select the frequency band"),
    ("Rectify", "Extract magnitude or envelope"),
    ("Smooth", "Reduce short-term variation"),
    ("Transform", "Derivative, integral, or another transform"),
    ("Downsample", "Reduce the output rate"),
    ("Normalize", "Scale the processed result"),
]
figure(
    "viewer-pipeline",
    "The same stage order for every channel",
    '<ol class="bv-pipeline">'
    + "".join(
        f"<li><strong>{escape(title)}</strong><span>{escape(body)}</span></li>"
        for title, body in pipeline_stages
    )
    + "</ol>",
    "Disabled stages are skipped. Processing is applied independently to each contiguous segment, preserving recording gaps.",
)

gap = text(18, 28, "Process contiguous segments independently", "bv-svg-heading")
gap += rect(18, 64, 262, 96, "bv-svg-display") + text(
    36, 95, "Segment A", "bv-svg-heading"
)
gap += text(36, 133, "Apply the processing chain")
gap += rect(410, 64, 270, 96, "bv-svg-display") + text(
    428, 95, "Segment B", "bv-svg-heading"
)
gap += text(428, 133, "Apply the processing chain")
gap += text(345, 105, "Gap", anchor="middle") + text(
    345, 132, "No samples", "bv-svg-small", "middle"
)
gap += arrow(18, 190, 680, 190) + text(
    680, 216, "Original time axis →", "bv-svg-small", "end"
)
figure(
    "viewer-gaps",
    "Preserving gaps during processing",
    svg(
        700,
        232,
        "Two independent processing segments are separated by a gap. The gap remains on the original time axis; the second segment is not shifted earlier.",
        gap,
    ),
    "The Viewer leaves a break where samples are missing. Processed recordings preserve the same segment boundaries and gaps.",
)

figure(
    "import-layers",
    "Imports flow toward lower layers",
    '<ol class="bv-pipeline">'
    + "".join(
        f"<li><strong>{escape(title)}</strong><span>{escape(modules)}</span></li>"
        for title, modules in [
            ("Launcher", "launcher"),
            ("Apps", "monitor · configurator · viewer · editor · server_app"),
            ("Interface", "ui"),
            ("Connections", "client · server"),
            ("Formats", "formats · signal_schemes · diagnostics"),
            ("Processing", "processing"),
            ("Data types", "datatypes"),
            ("Utilities", "utils"),
            ("Protocol", "protocol"),
            ("Constants", "constants"),
        ]
    )
    + "</ol>",
    "The import-linter contract permits dependencies on lower layers. "
    "A separate contract keeps the server package free of Qt.",
)

print(f"Generated {len(list(OUTPUT.glob('*.html')))} diagrams in {OUTPUT}")
