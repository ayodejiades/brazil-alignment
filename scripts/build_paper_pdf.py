"""Build paper/paper.pdf from paper/paper.md.  Run:  .venv/bin/python scripts/build_paper_pdf.py
Needs: pip install markdown, and Google Chrome (headless print to PDF). Figures are read from ../figures/."""
import re
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "paper" / "paper.md"
HTML = ROOT / "paper" / "paper.html"
PDF = ROOT / "paper" / "paper.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: Letter; margin: 0.42in; }
body { font-family: 'Times New Roman', Times, serif; font-size: 9pt; line-height: 1.18; max-width: 7.2in; margin: 0 auto; }
h1 { font-size: 14pt; text-align: center; margin: 0 0 6pt; }
h2 { font-size: 10.5pt; margin: 6pt 0 2pt; }
h3 { font-size: 9.5pt; font-style: italic; margin: 6pt 0 2pt; }
p { margin: 3pt 0; text-align: justify; }
table { page-break-inside: avoid; border-collapse: collapse; width: 100%; font-size: 9pt; margin: 3pt 0; }
th, td { border-top: 1px solid #000; border-bottom: 1px solid #000; padding: 2pt 4pt; text-align: left; }
img { display: block; max-width: 46%; margin: 2pt auto; }
code { font-size: 9pt; }
p:has(+ p > img), p:has(> img) { page-break-inside: avoid; }
.refs p { padding-left: 0.3in; text-indent: -0.3in; font-size: 7.5pt; text-align: left; }
"""

text = MD.read_text().replace("<<", "&lt;&lt;").replace(">>", "&gt;&gt;")
html_body = markdown.markdown(text, extensions=["tables", "sane_lists"])
# keep the table caption and the table on one page
html_body = re.sub(r"(<p><strong>Table 1</strong></p>.*?</table>)", r'<div style="break-inside: avoid">\1</div>', html_body, flags=re.S)
# hanging indent for the reference list
html_body = re.sub(r"(<h2>References</h2>)(.*?)(<h2>)", lambda m: m.group(1) + '<div class="refs">' + m.group(2) + "</div>" + m.group(3), html_body, flags=re.S)
HTML.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>paper</title><style>{CSS}</style></head><body>{html_body}</body></html>")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", HTML.as_uri()],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
print("wrote", PDF)
