# Architecture

Follow a recording from the Monitor to the instrument and back. The Monitor requests acquisition, the backend collects samples, and the server writes the recording and sends a separate stream for live display.

--8<-- "includes/acquisition-flow.html"

## Components and extensibility

What needs to change to support a new instrument? Start with [component responsibilities](components/index.md), then follow the [backend implementation guide](adding-a-backend.md) from device discovery to the first recorded channel.

## Data Flow

What happens after the operator presses **Start**? Trace the [control and sample paths](../data-flow/index.md) across TCP connections, process queues and the recording writer.

## Protocol

What must two components agree on to interpret a study or a signal? The [protocol reference](../reference/index.md) defines configuration keys, channel identities, wire messages and recording fields.

## Guarantees

Which samples survive an interruption, and how closely do signals from different instruments align? The [data guarantees](../guarantees/index.md) describe what BioView preserves during a run, where samples can be lost and how to check a recording before analysis.
