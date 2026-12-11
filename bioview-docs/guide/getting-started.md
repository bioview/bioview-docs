# Getting Started

This is where it gets fun! BioView comes with a bunch of apps, not all of which may be of use to you *(at least not right away)*, so we will proceed in order. This guide assumes that you have everything [installed](../installation.md) and ready to go.

## Verifying Devices

First of all, you should verify that the devices connected to your PC are actually being recognized by BioView. You can do that simply by opening up [BioView Configurator](../apps/configurator.md). Carefully check that all devices you want to work with are listed in the UI. Once you confirm, you're ready to write up an experiment configuration and go forth!

![](https://i.pinimg.com/originals/b5/b5/25/b5b525642d31fc32571618da55f973e5.gif)

## Designing Studies

A study design usually includes specifying a few key components -

1. **Devices to be used.** This also includes things such as how the devices are to be configured (which may be a device-specific implementation detail).
2. **Data Specification.** This includes things such as places to save data, granularity of data saving, and whether data even needs to be saved.
3. **(Optional) Fixed-Time Modes.** Studies can be created to have a fixed run-time *(or you can just wing it if you so desire)* for repeatable runs. This is particularly useful when coupled with an [instruction set](/guide/bvi-files).

All the above *(and more)* is specified in a ```.bvi``` file. We strongly recommend using the [graphical BVI editor](/apps/bvi-editor) to create and edit these files as it includes parameter type and data validation by default. However, since this is essentially a JSON file under the hood, feel free to edit it in a text editor of your choice.

## Data Acquisition

Once you're done with making the configuration file, you can start a study by simply double-clicking on a ```.bvi``` file which opens a monitor with all the variables in UI loaded from your configuration. Detailed instructions on using the monitor are [found here](/apps/monitor). After you're done with studies, collected data can be viewed (and post-processed) using the [BioView viewer](/apps/viewer).