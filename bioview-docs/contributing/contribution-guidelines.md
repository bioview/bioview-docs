# Contribution Guidelines

If you've added support for a device, found something we can improve or worked out how to reproduce a stubborn bug, we'd like to hear about it. Start by getting the project running locally, then make a change a reviewer can reproduce and understand. If you use a coding agent along the way, the same review expectations apply. [AI Policy](agentic.md)

## Development setup

### Prerequisites

* **Git**, on `PATH`. On Windows use Git Bash or PowerShell.
* **Python 3.13** (the package requires `>=3.13, <3.14`).
* **[Poetry](https://python-poetry.org) 2.**
* **UHD 4.11 with Python bindings**, only if you work on the USRP backend against
  real radios (see [Driver Requirements](../installation.md#driver-requirements)).
* **BHAPI (`mpdev.dll`)**, Windows only, only for a real BIOPAC unit.

You can start even if the lab is closed and you don't have a radio or BIOPAC unit handy. The regular test suite runs the backends with simulated devices, so it doesn't need their drivers.

### Setting up

```bash
git clone https://github.com/bioview/bioview.git
cd bioview
poetry install                  # every dependency, pinned to poetry.lock
poetry run pre-commit install   # ruff check + format on every commit
```

Run an app:

```bash
poetry run bioview [study.bvi]          # Monitor
poetry run bioview-editor [study.bvi]   # BVI Editor
poetry run bioview-configurator
poetry run bioview-viewer [recording.bvr]
poetry run bioview-server-app
poetry run bioview-bug-reporter
poetry run bioview-server --local       # headless server; --help lists options
```

The Monitor and Configurator start, or reuse, a localhost server of their own;
there is no need to start one manually. VS Code launch configurations for every app
and test suite are in `.vscode/`.

## Repository layout

```text
src/bioview/
├── launcher.py        # --role dispatch, shared-server lifetime
├── monitor.py         # acquisition window
├── configurator.py    # device listing and naming
├── viewer.py          # recording viewer
├── editor.py          # BVI Editor
├── server_app.py      # windowed server for other machines
├── bug_reporter.py    # run logs and log storage settings
├── client/            # protocol client, its workers, local-server lifetime
├── server/            # server, Backend base classes, device backends, shared workers
├── constants/         # ports, timeouts, queue depths, version
├── datatypes/         # DataSource, configuration classes and the .bvi schema
├── diagnostics/       # the known-issue catalogue
├── formats/           # .bvr reader and processed-file writer
├── processing/        # Viewer preprocessing stages and statistics
├── protocol/          # Command / Response / status enums, handshake
├── signal_schemes/    # CW, FMCW, pulsed Doppler, calibration, DPIC
├── ui/                # Qt widgets shared by the apps, theme
└── utils/             # framing, bounded-queue policies, filtering
tests/                 # one folder per area; tests/server/fakes simulates hardware
tools/                 # analyze.py, release.py, edge_lag.py, schema_docs.py
installer/             # installers for all three platforms, driven by build.toml
```

[Components and extensibility](../architecture/components.md) explains how these fit together, and
[Conventions and naming](../architecture/conventions.md) the naming rules.

## Code rules

Write code you can walk another researcher through. When someone opens your change in review, they should be able to follow the device setup, what can fail and how the run gets cleaned up. A small change with a clear reason is much easier to review.

* **No backward compatibility before 1.0.** No shims for old data formats,
  configuration keys or clients. Rename a key everywhere instead.
* **Comments say what the code cannot**, in at most two lines: why a lock is not
  taken, why a copy is unconditional. Docstrings are one line. No history or
  narrative in code; design rationale goes on this site, linked from a docstring if
  needed.
* **Names state meaning**, with units where they apply (`per_line_duration`,
  `time_budget_s`), as described in [Conventions](../architecture/conventions.md).
* **Behaviour shared by every backend lives in the base `Backend`**, including
  logging and status messages; a subclass supplies only what differs.
* **Prefer a real seam to a monkeypatch**: an injected dependency or a real API.
* **Remove what nothing runs.** Code only tests use, and its tests, go together.
* **Configuration keys are declared in the schema.** A new key goes in the
  configuration class *and* in `datatypes/configuration/schema.py`, or
  `tests/core/test_config_schema.py` fails.
* **Update the docs in the same change** when behaviour a page describes changes.

Style is enforced by tools: [PEP 8](https://peps.python.org/pep-0008/) via `ruff`
(line length 89, rules `E,W,F,I,UP,B,SIM,C90`, McCabe complexity ≤ 10),
`ruff format` for formatting, and type annotations on public functions and
classes. `pre-commit` runs ruff before a commit; do not push past the hooks.

## Checks

```bash
poetry run pytest                     # the full suite; Qt runs offscreen, no hardware
poetry run pytest --hardware          # also tests that need attached devices
poetry run python tools/analyze.py    # lint, format, import contracts, cycles,
                                      # duplication, dead code, dependencies,
                                      # and a recording-sync benchmark
```

`tools/analyze.py` also records sessions with one group of every device type on
simulated hardware and fails if start/end skew or stamp jitter between devices
exceeds 25 ms (`--sync-seconds`, `--sync-runs`, `--sync-tolerance-ms`;
`--sync-runs 0` skips it). CI runs the analysis on Linux and the test suite on
Linux, macOS and Windows for every pull request.

### Tests

* Name a test for the rule it checks: `test_reset_prunes_empty_blocks`.
* Hardware is simulated in `tests/server/fakes` at the driver boundary, so the real
  backends run unchanged: `uhd` models the B2xx, N2xx, X3xx and N3xx families,
  `mpdev` a BIOPAC MP unit, `sounddevice` a host audio input, each paced in real
  time. `fakes.simulated` registers backends that install these in the server's
  child processes, so a test can run a whole session through a real server.
* Behaviour the code does not get right yet is pinned with a strict `xfail` naming
  the work that will fix it.
* Fewer, parametrized tests beat many near-copies; the suite is read by reviewers.
  No wall-clock benchmarks in the suite, and no tests for bugs a restructure has
  made impossible.

## Pull requests

* Tell us what happened before the change, what happens with it and how you checked. Name the tests you ran and the actual hardware you tried, if any.
* Keep the pull request focused. A reviewer should be able to explain what it does without sifting through unrelated edits.
* Open unfinished work as a draft and say what is missing.
* Leave version bumps and releases to the maintainer (`tools/release.py`).
* Link the issue the change addresses, if there is one.

Bugs and ideas go in [issues and discussions](reporting.md).
