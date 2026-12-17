# Overhead
c
During a run, the instruments can keep sending samples even while the disk or plots fall behind. BioView uses bounded queues so that work can't pile up indefinitely. The limits below count chunks. How much memory and recording time a chunk represents depends on the channel count, chunk size and sample rate in your study.

| Buffer | Capacity | When full |
| --- | ---: | --- |
| Raw USRP receive queue, per radio | 8 chunks | Wait up to 100 ms, then discard the incoming chunk. |
| Save queue, per group | 64 chunks | Wait up to 100 ms, then discard the incoming chunk. |
| Shared save queue, to the writer | 256 chunks | Wait up to one second, then discard the incoming chunk. |
| Display queues | 16 chunks per group, 32 in the shared queue | Try to evict the oldest chunk to make room for the current one. |

When you're watching a live plot, the latest signal is usually what you want. A full display queue can discard its oldest chunk to make room. The recorder gives a slow disk a little time to catch up and keeps what was already queued. If a save chunk drops, the chunks that follow keep their own times and indices. Losing 100 indexed samples at 1 kHz leaves a 100 ms gap in that signal.

This trade-off is familiar from real-time applications that use UDP and can tolerate missing updates. BioView's Monitor connections use TCP. The discard decisions above happen in BioView's queues, before a display update reaches the socket. [UDP specification (RFC 768)](https://www.rfc-editor.org/rfc/rfc768.html)

## Processing and plotting

A USRP at its default 1 MHz input rate sends 10 kHz to the recorder and 1 kHz to the Monitor. The Monitor averages consecutive display samples as needed to stay within 2,000 points per visible trace. You can show a longer interval without making the plot keep more points. The recorder still receives 10 kHz. Actual CPU and disk load depend on what you're acquiring and on the computer that's doing the work. [Streaming and recording](../architecture/streaming.md)
