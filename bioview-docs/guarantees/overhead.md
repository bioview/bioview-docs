# Overhead

If the disk stalls or the plots fall behind, your instruments can keep sending data. BioView caps its queues so the backlog has a limit. Capacity is measured in chunks, so memory use depends on the number of channels and how many samples each chunk holds.

## What happens when a queue fills

The display path tries to discard the oldest queued update to make room for a newer one. That's the same trade-off you make in a real-time application built on UDP that can tolerate a missed update. BioView makes the choice in its own queues and sends the surviving updates over TCP.

The save path gives the recorder a short wait to catch up. If it still has no room, it drops the incoming chunk. Later chunks keep their original times and indices. For example, losing 100 indexed samples at 1 kHz leaves a 100 ms gap. See [queue sizes and wait times](../architecture/streaming.md#bounded-queues-and-drop-policy) and [checking the recording](integrity.md#check-a-recording).

## Processing and plotting

A USRP at the default 1 MHz sends 10 kHz to the recorder and 1 kHz to the Monitor. If you widen the plot, the Monitor averages consecutive display samples to stay within 2,000 points per visible trace. Your recording still gets the saved-rate stream. The channel count and rates you choose determine the work your computer has to keep up with.
