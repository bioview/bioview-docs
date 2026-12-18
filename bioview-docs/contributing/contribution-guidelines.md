# Contribution Guidelines

If you want to add support for a new type of device, found something we can improve upon, or worked out how to reproduce a stubborn bug, we'd like to hear about it. Start by getting the project running locally, then make a change a reviewer can reproduce and understand. If you use a coding agent along the way, the same review expectations apply. Refer to our [AI Policy](agentic.md) for more. 

## Development setup

### Prerequisites

* **Git**, on `PATH`. On Windows use Git Bash or PowerShell.
* **Python 3.13** (the package requires `>=3.13, <3.14`).
* **[Poetry](https://python-poetry.org) 2.**
* **Device-specific drivers/APIs**, depending on what you work with

We try to setup our test suites to run with simulated devices to catch gross errors even if you don't have a device handy, although testing code on actual hardware is **highly recommended**.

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

The Monitor and Configurator start, or reuse, a localhost server of their own and there is no need to start one manually. To make testing easier, we supply VS Code debug configurations for every app in `.vscode/`.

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

Write code you can walk another researcher through. When someone opens your change in review, they should be able to follow the device setup, what can fail and how the run gets cleaned up. This is because small changes with clear reasons are so much more easier to review and work with -

* **Comments say what the code cannot**, in at most two lines: why a lock is not taken, why a copy is unconditional. Please restrict your verbosity to the docs website (this one!) and keep docstrings compact, typically about one line each.
* *Variable names should be meaningful**, and include units where they apply (`per_line_duration`, `time_budget_s`), as described in [Conventions](../architecture/conventions.md).
* **Common behavior should be in super-classes**, including logging and status messages. That said, do not make changes to super classes if only one subclass needs it and there is no rationale for others to need it.
* **Avoid monkeypatching your code**, this is especially important given AI code.
* **Minimize redundant code,** especially important with AI.
* **Update docs in the same change** if you are changing code behavior!

We enforce style is enforced through a bunch of tools:

* [PEP 8](https://peps.python.org/pep-0008/) via `ruff`
* `ruff format` for formatting, and type annotations on public functions and
classes.
* Finally, we run `pre-commit` for ruff before a commit.

## Checks

```bash
poetry run pytest                     # the full suite; Qt runs offscreen, no hardware
poetry run pytest --hardware          # also tests that need attached devices
poetry run python tools/analyze.py    # lint, format, import contracts, cycles,
                                      # duplication, dead code, dependencies,
                                      # and a recording-sync benchmark
```

`tools/analyze.py` also records sessions with one group of every device type on simulated hardware and fails if start/end skew or stamp jitter between devices exceeds 25 ms (`--sync-seconds`, `--sync-runs`, `--sync-tolerance-ms`; `--sync-runs 0` skips it). CI runs the analysis on Linux and the test suite on Linux, macOS and Windows for every pull request. This is a good way for new backend implementations to validate they have not broken stuff!

### Tests

We expect full test coverage for backends wherever possible -

* Name a test for the rule it checks: `test_reset_prunes_empty_blocks`.
* Simulate hardware for testing in `tests/server/fakes`. `fakes.simulated` registers backends that install these in the server's
  child processes, so a test can run a whole session through a real server.
* Behavior the code does not get right yet is pinned with a strict `xfail` naming the work that will fix it.
* Try aiming for targeted, well-thought tests because... *quality >> quantity.*

## Pull requests

* Tell us what happened before the change, what happens with it and how you checked. Name the tests you ran and the actual hardware you tried, if any.
* Keep the pull request focused. A reviewer should be able to explain what it does without sifting through unrelated edits.
* Open unfinished work as a draft and say what is missing.
* Leave version bumps and releases to the maintainer (`tools/release.py`).
* Link the issue the change addresses, if there is one.

Broadly, refer to [our bugs and feature reporting guidelines](reporting.md).
