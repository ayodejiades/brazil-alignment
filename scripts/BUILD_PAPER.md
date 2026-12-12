# Rebuild the paper PDF yourself (no Claude needed)

1. Edit `paper/paper.md` (plain Markdown).
2. If results changed, regenerate figures first:
   `.venv/bin/python analysis/figures.py`
3. Build the PDF:
   `.venv/bin/python scripts/build_paper_pdf.py`   ->  `paper/paper.pdf`
4. Check it is 2 pages: `pdfinfo paper/paper.pdf | grep Pages`
5. Check numbers and style: `rops-claims verify . --paper paper/paper.md` and `rops-lint paper/paper.md`

Needs: the project's `.venv` (has `markdown`; if missing, `.venv/bin/pip install markdown`) and Google Chrome at
`/Applications/Google Chrome.app` (used headless to print the PDF). If the PDF runs to 3 pages, shrink the figure
(`max-width` in `scripts/build_paper_pdf.py`), cut a sentence, or reduce `font-size`.
No-script alternative: open `paper/paper.html` in Chrome, File > Print > Save as PDF (turn headers and footers off, margins None).
