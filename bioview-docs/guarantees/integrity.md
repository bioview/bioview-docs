# Integrity

![](https://imgs.xkcd.com/comics/data_error_2x.png)

So as to avoid data errors *(and the potential catastrophic fallout)*, BioView tries to ensure data integrity by prepending and appending metadata sample records to `.bvr` recording files during experiment runs. Metadata also includes information on start/end times, target sample rates, measured sample rates, annotations, parameter changes, and more. For convenience, all metadata is easily viewable in [Viewer](../introduction/apps/viewer.md)

## What survives a crash

By default, the writer flushes a batch after 16 records across all devices. It also flushes a partial batch when its input queue is idle for 100 ms and on orderly shutdown. A record holds one chunk from one device, so 16 records can represent different lengths of time.

After a server crash, a file with a readable header can be opened through its last complete record. An incomplete final record is skipped. Samples still in a device buffer, in a queue or in the writer's pending batch can be lost, along with metadata awaiting the trailer. A crash immediately after opening the file can also leave the header incomplete. The writer flushes to the operating system without calling `fsync`, so a power failure can lose data the operating system had accepted.

## Timed routines

For a routine of duration `T`, the server sets a common target end of `t0 + T`. For each device with saved sampling rate `fs`, the writer accepts at most `round(T × fs)` samples per channel. A two-second routine at 1 kHz therefore saves at most 2,000 samples per channel, even if the Monitor sends Stop late. An early stop or device failure can shorten the stream. A missing chunk can leave a gap even when later chunks bring the total to 2,000.

## Check a recording

`complete` indicates that the file has a trailer. Check sample counts and gaps separately. A gap identifies missing indices between two recorded chunks. Loss before the first chunk, after the last chunk or before the device increments its counter may leave no such evidence.

```python
from bioview.formats import open_bvr

with open_bvr("session.bvr") as run:
    print("Finalized:", run.complete)
    for device in run.devices:
        print(device.device_id, device.num_samples, device.gaps())
    for note in run.notes():
        print(note)
```

The [recording format](../protocol/bvr-format.md) describes the fields available with and without a trailer.
