# Guarantees

A recording can close cleanly and still contain a gap. Two devices can also record the same interval while sampling at different instants. BioView stores each device's sample indices and acquisition times so that both properties can be examined after the run.

| Question | Where to look |
| --- | --- |
| Which samples survive an interruption? How many should a timed routine contain? | [Integrity](integrity.md) |
| How do signals share a timeline when the instruments have independent clocks? | [Synchronicity](synchronicity.md) |
| When acquisition outpaces plotting or disk writes, which samples are discarded? | [Overhead](overhead.md) |
| What happens to the recording and the Monitor when a driver, server or disk fails? | [Safety](safety.md) |
