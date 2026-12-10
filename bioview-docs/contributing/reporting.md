# Reporting Bugs and Issues

File software and installer issues in the [BioView issue tracker](https://github.com/bioview/bioview/issues). For an error on this site, include the page link and the correction in the [documentation tracker](https://github.com/bioview/bioview-docs/issues).

## Reporting Bugs

Before submitting a report, reproduce the problem with the smallest practical
configuration and inspect `server.log` in the BioView cache directory. A server
started by the GUI runs without a console, so this log contains the acquisition
messages needed to identify device-side faults. See
[Troubleshooting](../home/troubleshooting.md).

### Files to Include

* **Version.** Report the BioView version you currently are running.
* **Platform.** OS and version.
* **Device.** Model, connection (USB or Ethernet), and whether the Configurator lists it. If possible, include the version of the driver.
* **Steps to Reproduce**, including expected behavior and what happened instead.
* **A minimal configuration file**, trimmed to what still reproduces the fault.
* **Screenshots**, especially if it is a UI bug.

### Not sure whether it is a bug?

Some reported behaviors reflect acquisition rules rather than faults. For
example, streaming is refused after incomplete initialization, and dropped
chunks are counted with rate-limited logging. A BioView radio alias is stored
locally and does not change the device's name in other applications. Consult the
relevant guide first; use a GitHub Discussion when the behavior is unclear or
its explanation appears to be missing.

## Discussions
For an idea that is not yet a proposal — an approach you want a second opinion
on, or a question about whether something is already possible — open a GitHub
Discussion rather than an issue.
