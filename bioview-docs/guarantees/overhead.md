# Overhead

The acquisition workers limit how much data can wait for processing, recording or display. Queue capacity is measured in chunks. A study's channel count, chunk size and sampling rates determine how many bytes and how much time each queue can hold.

| Buffer | Capacity | When full |
| --- | ---: | --- |
| Raw USRP receive queue, per radio | 8 chunks | Wait up to 100 ms, then discard the incoming chunk. |
| Save queue, per group | 64 chunks | Wait up to 100 ms, then discard the incoming chunk. |
| Shared save queue, to the writer | 256 chunks | Wait up to one second, then discard the incoming chunk. |
| Display queues | 16 chunks per group, 32 in the shared queue | Try to evict the oldest chunk to make room for the current one. |

The display favors the latest observation because replaying a stale plot during an experiment would delay every subsequent update. The save path gives the writer time to absorb a short stall and preserves the chunks already queued. If the stall continues, acquisition moves on. Later chunks retain their original sample indices and times. For example, losing 100 indexed samples at 1 kHz leaves a 100 ms gap in that device's signal. BioView does not fill the gap or replay the missing samples.

This trade-off is familiar from real-time applications that use UDP and can tolerate missing updates. BioView's Monitor connections use TCP. The discard decisions above happen in BioView's queues, before a display update reaches the socket. [UDP specification (RFC 768)](https://www.rfc-editor.org/rfc/rfc768.html)

## Processing and plotting

At the default USRP settings, the backend reduces a 1 MHz input to 10 kHz for saving and 1 kHz for display. The Monitor further averages consecutive display samples as needed to keep a trace's visible window within 2,000 points. Plot reduction leaves the saved stream at 10 kHz. These limits bound queue depth and plot size. CPU use and disk throughput still depend on the study and the acquisition computer. See [Streaming and Recording](../architecture/streaming.md).
