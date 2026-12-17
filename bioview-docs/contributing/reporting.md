# Reporting Bugs and Issues

Bugs are everywhere. Sometimes they may be features. Regardless, if something is not letting you use BioView as you would like to, let us know.

![](https://imgs.xkcd.com/comics/workflow.png)

File software and installer issues in the [BioView issue tracker](https://github.com/bioview/bioview/issues). For an error on this site, include the page link and the correction in the [documentation tracker](https://github.com/bioview/bioview-docs/issues).

## Reporting Bugs

While using BioView, if you face an error, more often that not, it will show up as a properly formatted alert in the UI itself with more details. However, if you get badly formatted errors or unexpected behavior or just silent log errors, have a look at the built-in **Bug Reporter** application. Use it to export the most recent log of a run with errors while making your request.

[![BioView Bug Reporter with a sample Server log selected and the Copy log and Open file buttons visible](../assets/bug-reporter-showcase.svg)](../assets/bug-reporter-showcase.svg)

Use **Copy log** to copy the full text or **Open file** to open the original in your system's default app. [Collecting logs for a bug report](../contributing/reporting.md#collect-logs-with-bioview-bug-reporter)

!!! tip "Change where logs are stored"
    Open **Settings…** to choose a log folder and set how many runs to keep per app. The settings apply to new runs. Use **Browse logs…** to open a file from the old folder.

    ![Bug Reporter log settings showing the log folder and the default retention of 30 logs per app](../assets/bug-reporter-log-settings.png)
    
### Collect logs with BioView Bug Reporter

1. Open **BioView Bug Reporter** from your application launcher. From a source
   checkout, run `poetry run bioview --role bug-reporter`.
2. Select the run by application and start time. For a device or recording
   problem, include the **Monitor** and **Server** logs. Use **Server console**
   if a server started by the Monitor or Configurator failed before it could
   write a run log. For a remote acquisition, collect the server logs on the
   computer connected to the instruments.
3. Review the log for details you want to keep private. Select **Copy log** to
   paste the full text or an excerpt into the issue. Select **Open file** to
   open the original in your system's log viewer or text editor. Its path is
   displayed above the preview so you can find the file when attaching it.

Use **Refresh** to load newly saved logs. For a large file, the preview shows
the end of the run and **Copy log** still copies the entire file.

#### Log storage

BioView keeps the 30 most recent run logs per application by default. Open
**Settings…** to choose the log folder and how many runs to keep. Changes apply
to new runs. BioView leaves active logs in place while their writers are open.
Logs in the old folder stay there when you change the location. Use **Browse
logs…** to open one of those files or a log collected on another computer.

### Files to Include

* **Version.** Include the BioView version.
* **Platform.** OS and version.
* **Device.** Model, connection (USB or Ethernet), and whether the Configurator lists it. If possible, include the version of the driver.
* **Steps to Reproduce**, including expected behavior and what happened instead.
* **A minimal configuration file**, trimmed to what still reproduces the fault.
* **Run logs** from each affected app or acquisition server, collected in Bug Reporter.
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
