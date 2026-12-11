# Collected Mathematical Notes: LaTeX interior

This book's interior is typeset with pdflatex rather than bookmaker's HTML pipeline, because the content is
LaTeX mathematics (tikz-cd, tcolorbox definitions, amsthm) from Anthony's Overleaf projects.

1. Fetch each project's source into a folder (`src/`) using the file names in `GROUPS` in `build.py`
   (Topology's `\input` files go in `src/topology/`).
2. `MATHBOOK_SRC=src python build.py` writes `Collected Mathematical Notes.tex`: one self-contained file
   (preamble merged from the projects' shared template, labels prefixed per project, the Möbius paper's
   bibliography inlined from `mobact.bbl`, its one PNG figure redrawn in TikZ).
3. Run pdflatex three times. US Letter, black-and-white (`xcolor` gray), inner margin 1.25 in.
4. Copy the PDF to `output/math-notes-interior.pdf`, set `pages` in book.json, then
   `python bookmaker.py cover books/math-notes/book.json` and `python bookmaker.py preflight books/math-notes/book.json`.
