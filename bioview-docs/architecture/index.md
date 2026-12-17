# Architecture

When you click **Start** in the Monitor, the computer with the instruments does the acquiring and saving. The Monitor sends the command and gets a display stream back. This is how you can run the experiment from your laptop while leaving the instruments and recording on a lab computer.

--8<-- "includes/acquisition-flow.html"

## Components and extensibility

If you're adding an instrument, start with the components that already handle plotting, recording and timing. Then follow a backend from discovery to its first recorded channel. [Components and extensibility](components/index.md) · [Adding a device backend](adding-a-backend.md)

## Data Flow

What happens after the operator presses **Start**? Trace the [control and sample paths](../data-flow/index.md) across TCP connections, process queues and the recording writer.

## Protocol

When you're reading a recording or calling the server directly, the names and formats matter. You can look up configuration keys, channel identities, wire messages and recording fields. [Protocol](../reference/index.md)

## Guarantees

See [Integrity](../guarantees/integrity.md) for which samples survive an interruption and how to check a recording for gaps. See [Synchronicity](../guarantees/synchronicity.md) for how signals from different instruments align.
