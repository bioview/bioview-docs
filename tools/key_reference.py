"""Generate the tabbed key reference from BioView's schema tables."""

from pathlib import Path
import re
import subprocess
import sys
from textwrap import indent


def main() -> None:
    docs = Path(__file__).resolve().parents[1]
    generator = docs.parent / "bioview" / "tools" / "schema_docs.py"
    tables = subprocess.check_output([sys.executable, str(generator)], text=True)
    preamble, *blocks = re.split(r"^### .+ \(`([^\n`]+)`\)\n", tables, flags=re.M)
    if preamble.strip() or not blocks:
        raise ValueError("Expected one level-three heading per schema block")

    labels = {"EXPERIMENT": "Experiment", "MICROPHONE": "Microphone"}
    tabs = []
    for block_type, body in zip(blocks[::2], blocks[1::2], strict=True):
        label = labels.get(block_type, block_type)
        content = re.sub(r"^#### (.+)$", r"**\1**", body.strip(), flags=re.M)
        tabs.append(f'=== "{label}"\n\n{indent(content, "    ")}')

    output = docs / "bioview-docs" / "includes" / "key-reference.txt"
    output.write_text("\n\n".join(tabs) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
