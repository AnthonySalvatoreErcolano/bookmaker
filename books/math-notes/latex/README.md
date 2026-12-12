# Collected Mathematical Notes: LaTeX interior

This book's interior is typeset with pdflatex rather than bookmaker's HTML pipeline, because the content is
LaTeX mathematics (tikz-cd, tcolorbox definitions, amsthm) from Anthony's Overleaf projects.

1. Fetch each project's source into a folder (`src/`) using the file names in `GROUPS` in `build.py`
   (Topology's `\input` files go in `src/topology/`).
2. `MATHBOOK_SRC=src python build.py` writes one self-contained .tex per volume (Volume I: Study Notes;
   Volume II: Research Notebook, with a dot-grid notes page after every page, from `notes.tex`). Each file is
   (preamble merged from the projects' shared template, labels prefixed per project, the Möbius paper's
   bibliography inlined from `mobact.bbl`, its one PNG figure redrawn in TikZ).
3. `mk.sh` compiles both, running `fit.py` between passes to shrink the displays that overrun the text width
   by more than 20 pt. US Letter, black-and-white (`xcolor` gray), large margins (outer 1.6 in).
4. Copy the PDFs to `output/math-notes-vol1-interior.pdf` and `-vol2-`, set each volume's `pages` in book.json, then
   `python bookmaker.py cover books/math-notes/book.json` and `python bookmaker.py preflight books/math-notes/book.json`.
