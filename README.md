# BioView documentation

Edit the Markdown pages in `bioview-docs/`. MkDocs rebuilds the site and refreshes the browser when you save. Navigation lives in `mkdocs.yml`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r bioview-docs/requirements.txt
.venv/bin/mkdocs serve
```

On Windows, use `.venv\Scripts\python` and `.venv\Scripts\mkdocs`. Open the local address printed by MkDocs. Run `mkdocs build --strict` in the same environment to check the site before publishing.

## Editing the guides and references

Researchers use `introduction/guide/` to set up instruments and run studies. The pages in `architecture/` and `protocol/` describe the implementation. Check names, rates and file formats against the corresponding modules in the BioView source tree. The banner identifies the documented application version from `extra.bioview_version` in `mkdocs.yml`.

- **Example configurations** in `bioview-docs/examples/*.bvi` are downloadable and
  embedded into `introduction/guide/examples.md` with snippets (`--8<--`), so the page and the
  download cannot differ.
- **Key Reference** in `protocol/experiment-schema.md` uses the generated snippet
  `includes/key-reference.txt`. From the docs checkout, run
  `../bioview/.venv/bin/python tools/key_reference.py` with BioView installed
  in that environment. It uses the sibling repository's schema generator and
  renders one tab per registered block.

## Documentation figures

Figures are generated from editable HTML/SVG definitions in `tools/diagrams.py`
using only the Python standard library:

```bash
python3 tools/diagrams.py
.venv/bin/mkdocs build --strict
```

The generated snippets live in `bioview-docs/includes/diagrams/` and are included
with the existing snippets extension. Edit the generator, then regenerate; keep
queue depths, rates, and identifiers aligned with the named source modules.

`stylesheets/extra.css` supplies theme-aware colors and responsive layouts.
`javascripts/diagrams.js` adds the optional **Open larger** dialog, with Escape
and keyboard focus restoration. Figures and captions remain readable without
JavaScript; wide SVGs retain their label sizes and scroll on narrow screens.

Keep overview diagrams focused on one question. Use labels as well as color,
show process boundaries, and put reference field inventories in adjacent tables.
Inspect both themes at phone and desktop widths and at 200% zoom.
