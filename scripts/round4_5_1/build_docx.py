#!/usr/bin/env python3
"""Build the Round 4.5.1 DOCX manuscript from the TeX source with python-docx.

Requires python-docx (pip install python-docx).

Usage:
    python3 scripts/round4_5_1/build_docx.py \
        --tex manuscript/Scientific_Data_Round4_5_1_Final_Manuscript.tex \
        --out manuscript/Scientific_Data_Round4_5_1_Final_Manuscript.docx
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor
except ImportError as exc:  # pragma: no cover
    raise SystemExit("python-docx is required: pip install python-docx") from exc

ROOT = Path(__file__).resolve().parents[2]

TOKEN = re.compile(
    r"\\textbf\{([^{}]*)\}"
    r"|\\emph\{([^{}]*)\}"
    r"|\\texttt\{([^{}]*)\}"
    r"|\\url\{([^{}]*)\}"
    r"|\\href\{([^{}]*)\}\{([^{}]*)\}"
    r"|\\cite\{([^{}]*)\}"
    r"|\$([^$]*)\$"
    r"|\\v\{c\}"
    r"|\\\"\{?([aeiouyAEIOUY])\}?"
    r"|\\'\{?([a-zA-Z])\}?"
    r"|\\paragraph\{([^{}]*)\}"
    r"|\\ref\{([^{}]*)\}"
    r"|\\ldots"
    r"|\\&"
    r"|\\%"
    r"|\\_"
    r"|~"
    r"|--"
)

REFS: dict[str, str] = {}

ACCENTS = {"a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü", "y": "ÿ",
           "A": "Ä", "E": "Ë", "I": "Ï", "O": "Ö", "U": "Ü", "Y": "Ÿ"}
ACUTE = {"c": "ć", "e": "é", "a": "á", "i": "í", "o": "ó", "u": "ú", "y": "ý"}


def strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        idx = None
        i = 0
        while i < len(line):
            if line[i] == "\\":
                i += 2
                continue
            if line[i] == "%":
                idx = i
                break
            i += 1
        out.append(line[:idx] if idx is not None else line)
    return "\n".join(out)


def add_runs(par, text: str, base_bold: bool = False) -> None:
    pos = 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            r = par.add_run(text[pos:m.start()])
            r.bold = base_bold
        g = m.groups()
        if g[0] is not None:
            r = par.add_run(g[0]); r.bold = True
        elif g[1] is not None:
            r = par.add_run(g[1]); r.italic = True
        elif g[2] is not None:
            r = par.add_run(g[2]); r.font.name = "Consolas"; r.font.size = Pt(9.5)
        elif g[3] is not None:
            r = par.add_run(g[3]); r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8); r.underline = True
        elif g[4] is not None:
            r = par.add_run(g[5] or g[4]); r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8); r.underline = True
        elif g[6] is not None:
            r = par.add_run("[" + g[6] + "]"); r.font.superscript = True
        elif g[7] is not None:
            maths = g[7].replace("\\kappa", "κ").replace("\\%", "%")
            maths = re.sub(r"\\[a-zA-Z]+", "", maths)
            r = par.add_run(maths); r.italic = True
        elif m.group(0) == "\\v{c}":
            par.add_run("č")
        elif g[8] is not None:
            par.add_run(ACCENTS[g[8]])
        elif g[9] is not None:
            par.add_run(ACUTE.get(g[9], g[9]))
        elif g[10] is not None:
            r = par.add_run(g[10]); r.bold = True
        elif m.group(0).startswith("\\ref{"):
            par.add_run(REFS.get(m.group(0)[5:-1], "?"))
        elif m.group(0) == "\\ldots":
            par.add_run("…")
        elif m.group(0) == "\\&":
            par.add_run("&")
        elif m.group(0) == "\\%":
            par.add_run("%")
        elif m.group(0) == "\\_":
            par.add_run("_")
        elif m.group(0) == "~":
            par.add_run(" ")
        elif m.group(0) == "--":
            par.add_run("–")
        pos = m.end()
    if pos < len(text):
        r = par.add_run(text[pos:])
        r.bold = base_bold


def extract_braced(s: str, start: int) -> tuple[str, int]:
    """Given s[start] == '{', return (content, index_after_closing_brace)."""
    depth = 0
    i = start
    while i < len(s):
        if s[i] == "\\":
            i += 2
            continue
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1:i], i + 1
        i += 1
    raise ValueError("unbalanced braces")


def clean_paragraph(block: str) -> str:
    b = block.strip()
    b = re.sub(r"\\label\{[^}]*\}", "", b)
    b = re.sub(r"\\needspace\{[^}]*\}", "", b)
    b = re.sub(r"\\enlargethispage\{[^}]*\}", "", b)
    b = re.sub(r"\\setlength\{[^}]*\}\{[^}]*\}", "", b)
    b = re.sub(r"\\bibsep", "", b)
    return b.strip()


def add_table(doc: Document, block: str) -> None:
    cap = ""
    m = re.search(r"\\caption\{", block)
    if m:
        cap, _ = extract_braced(block, m.end() - 1)
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if "&" not in line or "\\\\" not in line:
            continue
        line = line.rstrip("\\").strip()
        cells = [c.strip() for c in re.split(r"(?<!\\)&", line)]
        rows.append(cells)
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    table = doc.add_table(rows=0, cols=ncol)
    table.style = "Table Grid"
    for idx, cells in enumerate(rows):
        row = table.add_row()
        for j in range(ncol):
            cell = row.cells[j]
            cell.text = ""
            par = cell.paragraphs[0]
            txt = cells[j] if j < len(cells) else ""
            add_runs(par, txt)
            for r in par.runs:
                r.font.size = Pt(9)
    if cap:
        lab = re.search(r"\\label\{(tab:[^}]*)\}", block)
        num = REFS.get(lab.group(1), "") if lab else ""
        p = doc.add_paragraph()
        r = p.add_run(f"Table {num}. ")
        r.bold = True
        add_runs(p, cap)
        for r in p.runs:
            r.font.size = Pt(9)
            r.italic = True
    doc.add_paragraph()


def add_figure(doc: Document, block: str, tex_path: Path) -> None:
    img = re.search(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", block)
    cap = ""
    m = re.search(r"\\caption\{", block)
    if m:
        cap, _ = extract_braced(block, m.end() - 1)
    if img:
        rel = img.group(1)
        candidates = [tex_path.parent / rel, tex_path.parent.parent / rel, ROOT / rel]
        p = next((c for c in candidates if c.exists()), None)
        if p is not None:
            if p.suffix.lower() == ".pdf":
                p = p.with_suffix(".png")
            if p.exists():
                doc.add_picture(str(p), width=Inches(6.1))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if cap:
        lab = re.search(r"\\label\{(fig:[^}]*)\}", block)
        num = REFS.get(lab.group(1), "") if lab else ""
        p = doc.add_paragraph()
        r = p.add_run(f"Fig. {num}. ")
        r.bold = True
        add_runs(p, cap)
        for r in p.runs:
            r.font.size = Pt(9)
            r.italic = True
    doc.add_paragraph()


def build(tex_path: Path, out_path: Path) -> None:
    raw = tex_path.read_text(encoding="utf-8")
    title = re.search(r"\\title\[[^\]]*\]\{([^}]*)\}", raw).group(1)
    abstract_m = re.search(r"\\abstract\{", raw)
    abstract, _ = extract_braced(raw, abstract_m.end() - 1)
    keywords = re.search(r"\\keywords\{([^}]*)\}", raw)
    body = raw.split("\\begin{document}", 1)[1].split("\\end{document}", 1)[0]
    body = strip_comments(body)
    body = re.sub(r"\\maketitle", "", body)
    ab_pos = body.find("\\abstract{")
    if ab_pos != -1:
        _, ab_end = extract_braced(body, ab_pos + len("\\abstract"))
        body = body[:ab_pos] + body[ab_end:]
    body = re.sub(r"\n(?=\\(?:sub)?section\b|\\begin\{(?:table|figure|itemize|verbatim)\}|\\bibitem\b|\\enlargethispage|\\needspace)", "\n\n", body)
    # label numbering for \\ref
    figs = iter(range(1, 100))
    tabs = iter(range(1, 100))
    secs = iter(range(1, 100))
    for lm in re.finditer(r"\\label\{((?:fig|tab|sec):[^}]*)\}", body):
        lab = lm.group(1)
        if lab.startswith("fig:"):
            REFS[lab] = str(next(figs))
        elif lab.startswith("tab:"):
            REFS[lab] = str(next(tabs))
        else:
            REFS[lab] = str(next(secs))
    body = "\n".join(
        line for line in body.splitlines()
        if not re.match(r"\\(author|affil|keywords|title)\*?", line.strip())
    )

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)

    # Title block
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(p, title)
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(17)

    for line in [
        "Yuxiang Sun (ORCID: 0000-0003-0165-7664, syx@mail.gzus.edu.cn), Nan Yin (ORCID: 0009-0007-3506-9592, yn@mail.gzus.edu.cn), Junhua Wei (ORCID: 0009-0009-9991-0138, weijunhua@nfu.edu.cn), Jinyi Wang (wangjinyi@nfu.edu.cn; corresponding author)",
        "School of Cyberspace Security, Guangzhou University of Software, Guangzhou, China",
        "School of Engineering, Nanfang College, Guangzhou, China",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(p, line)

    doc.add_heading("Abstract", level=1)
    p = doc.add_paragraph()
    add_runs(p, abstract)
    if keywords:
        p = doc.add_paragraph()
        r = p.add_run("Keywords: ")
        r.bold = True
        add_runs(p, keywords.group(1))

    bib_match = re.search(r"\\begin\{thebibliography\}\{[^}]*\}(.*?)\\end\{thebibliography\}", body, flags=re.S)
    bib_items: list[str] = []
    if bib_match:
        bib_items = re.findall(r"\\bibitem\{[^}]*\}\s*(.*?)(?=\\bibitem\{|$)", bib_match.group(1), flags=re.S)
        body = body[:bib_match.start()] + body[bib_match.end():]

    blocks = re.split(r"\n\s*\n", body)
    for raw_block in blocks:
        b = clean_paragraph(raw_block)
        if not b:
            continue
        if b.startswith("\\begin{verbatim}"):
            code = re.search(r"\\begin\{verbatim\}(.*?)\\end\{verbatim\}", b, flags=re.S)
            for line in (code.group(1) if code else "").strip("\n").splitlines():
                p = doc.add_paragraph()
                r = p.add_run(line if line else " ")
                r.font.name = "Consolas"
                r.font.size = Pt(9)
            continue
        if b.startswith("\\begin{thebibliography}"):
            doc.add_heading("References", level=1)
            items = re.findall(r"\\bibitem\{[^}]*\}\s*(.*?)(?=\\bibitem\{|\\end\{thebibliography\}|$)", b, flags=re.S)
            for i, item in enumerate(items, 1):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.3)
                p.paragraph_format.first_line_indent = Inches(-0.3)
                p.add_run(f"[{i}] ")
                add_runs(p, item.strip())
            continue
        if b.startswith("\\begin{figure}"):
            add_figure(doc, raw_block, tex_path)
            continue
        if b.startswith("\\begin{table}"):
            add_table(doc, raw_block)
            continue
        if b.startswith("\\begin{itemize}"):
            items = re.findall(r"\\item\s+(.*?)(?=\\item|\\end{itemize})", b, flags=re.S)
            for it in items:
                p = doc.add_paragraph(style="List Bullet")
                add_runs(p, clean_paragraph(it))
            continue
        m = re.match(r"\\section\*?\{([^}]*)\}(.*)", b, flags=re.S)
        if m:
            doc.add_heading(m.group(1), level=1)
            rest = clean_paragraph(m.group(2))
            if rest:
                p = doc.add_paragraph()
                add_runs(p, rest)
            continue
        m = re.match(r"\\subsection\*?\{([^}]*)\}(.*)", b, flags=re.S)
        if m:
            doc.add_heading(m.group(1), level=2)
            rest = clean_paragraph(m.group(2))
            if rest:
                p = doc.add_paragraph()
                add_runs(p, rest)
            continue
        p = doc.add_paragraph()
        add_runs(p, b)

    if bib_items:
        doc.add_heading("References", level=1)
        for i, item in enumerate(bib_items, 1):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.first_line_indent = Inches(-0.3)
            p.add_run(f"[{i}] ")
            add_runs(p, item.strip())

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"wrote {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", default=str(ROOT / "manuscript" / "Scientific_Data_Round4_5_1_Final_Manuscript.tex"))
    ap.add_argument("--out", default=str(ROOT / "manuscript" / "Scientific_Data_Round4_5_1_Final_Manuscript.docx"))
    args = ap.parse_args()
    build(Path(args.tex), Path(args.out))


if __name__ == "__main__":
    main()
