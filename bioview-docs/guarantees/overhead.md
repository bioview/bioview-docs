# Overhead

Low overheads are good... well, unless your pilot secretly wishes to be a racecar driver

![](https://imgs.xkcd.com/comics/grounded_2x.png)

BioView keeps track of data in multiprocessing circular buffers. Instruments put data into this queue and it is dequeued in chunks and sent to save and/or processed and sent to client for display. Now, you may have a condition where the disk may stall and saving may lag or plots may fall behind. These don't stop your instruments and they can keep sending data. There is a capacity built in to handle backlogs, but only for a finite duration. This is done to provide a nice balance between minimizing data loss and keeping RAM overhead low.

## What happens when a queue fills

The display path tries to discard the oldest queued update to make room for a newer one. That's the same trade-off you make in a real-time application built on UDP that can tolerate a missed update. BioView makes the choice in its own queues and sends the surviving updates over TCP. The save path gives the recorder a short wait to catch up. If it still has no room, it drops the incoming chunk. Later chunks keep their original times and indices. For example, losing 100 indexed samples at 1 kHz leaves a 100 ms gap. See [queue sizes and wait times](../data-flow/streaming.md#bounded-queues-and-drop-policy) and [checking the recording](integrity.md#check-a-recording).