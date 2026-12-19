#!/usr/bin/env python3
"""Create a single self-contained HTML version of the Round 4 manuscript for DOCX conversion."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "Scientific_Data_Round4_Final_Manuscript.tex"
OUT = ROOT / "Scientific_Data_Round4_Final_Manuscript.formatted.html"


def inline(s: str) -> str:
    s = html.escape(s)
    s = re.sub(r"\\textbf\{([^}]*)\}", r"<strong>\1</strong>", s)
    s = re.sub(r"\\emph\{([^}]*)\}", r"<em>\1</em>", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"<code>\1</code>", s)
    s = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>', s)
    s = re.sub(r"\\url\{([^}]*)\}", r'<a href="\1">\1</a>', s)
    s = re.sub(r"\\cite\{([^}]*)\}", lambda m: "<sup>[" + ",".join(m.group(1).split(",")) + "]</sup>", s)
    s = re.sub(r"\$([^$]+)\$", r"<em>\1</em>", s)
    s = s.replace("\\&", "&").replace("\\%", "%").replace("\\_", "_")
    s = s.replace("--", "\u2013").replace("---", "\u2014")
    s = re.sub(r"\\fnm\{([^}]*)\}\s*\\sur\{([^}]*)\}", r"\1 \2", s)
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)
    s = s.replace("{", "").replace("}", "")
    return s


def block_to_html(block: str) -> str:
    b = block.strip()
    if not b:
        return ""
    if b.startswith("\\subsection*") or b.startswith("\\section*"):
        m = re.match(r"\\(section|subsection)\*\{([^}]*)\}", b)
        return f"<h2>{inline(m.group(2))}</h2>" if m else ""
    m = re.match(r"\\section\{([^}]*)\}", b)
    if m:
        return f"<h1>{inline(m.group(1))}</h1>"
    m = re.match(r"\\subsection\{([^}]*)\}", b)
    if m:
        return f"<h2>{inline(m.group(1))}</h2>"
    if b.startswith("\\begin{figure}"):
        cap = re.search(r"\\caption\{(.*?)\}\\label", b, flags=re.S)
        img = re.search(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", b)
        parts = ["<figure>"]
        if img:
            p = (ROOT / img.group(1)).resolve()
            parts.append(f'<img src="{p.as_uri()}" alt="figure" />')
        if cap:
            parts.append(f"<figcaption>{inline(cap.group(1))}</figcaption>")
        parts.append("</figure>")
        return "".join(parts)
    if b.startswith("\\begin{table}"):
        cap = re.search(r"\\caption\{(.*?)\}\\label", b, flags=re.S)
        rows = re.findall(r"([^\\]+?)\\\\\s*", b, flags=re.S)
        out = ["<table>"]
        if cap:
            out.append(f"<caption>{inline(cap.group(1))}</caption>")
        for row in rows:
            cells = [c.strip() for c in row.split("&") if c.strip() and not c.strip().startswith("\\")]
            if not cells:
                continue
            tag = "th" if "\\toprule" in row or "\\midrule" in row else "td"
            out.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>")
        out.append("</table>")
        return "".join(out)
    if b.startswith("\\begin{itemize}"):
        items = re.findall(r"\\item\s+(.*?)(?=\\item|\\end{itemize})", b, flags=re.S)
        return "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"
    if b.startswith("\\begin{verbatim}"):
        code = re.search(r"\\begin\{verbatim\}(.*?)\\end\{verbatim\}", b, flags=re.S)
        return f"<pre>{html.escape(code.group(1)) if code else ''}</pre>"
    if b.startswith("\\bibitem"):
        return ""
    if b.startswith("\\begin{thebibliography}"):
        items = re.findall(r"\\bibitem\{[^}]*\}\s*(.*?)(?=\\bibitem|\\end\{thebibliography\}|$)", b, flags=re.S)
        return "<ol class='references'>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ol>"
    return f"<p>{inline(b)}</p>"


def main() -> None:
    text = TEX.read_text(encoding="utf-8")
    title = re.search(r"\\title\[[^\]]*\]\{([^}]*)\}", text).group(1)
    abstract = re.search(r"\\abstract\{(.*?)\}", text, flags=re.S).group(1)
    body = text.split("\\begin{document}", 1)[1].split("\\end{document}", 1)[0]
    body = re.sub(r"\\maketitle", "", body)
    body = re.sub(r"\\label\{[^}]*\}", "", body)

    # Remove preamble-like author/affiliation commands from body but keep them in the title block.
    body = re.sub(r"\\author\*?\[[^\]]*\]\{.*?\}\n?", "", body, flags=re.S)
    body = re.sub(r"\\affil\*?\[[^\]]*\]\{.*?\}\n?", "", body, flags=re.S)
    body = re.sub(r"\\keywords\{.*?\}\n?", "", body, flags=re.S)

    # Split into blocks by blank lines; nested environments remain in one block.
    blocks = re.split(r"\n\s*\n", body)
    body_html = "\n".join(block_to_html(b) for b in blocks)

    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
:root {{ --ink:#111827; --muted:#4b5563; --line:#d1d5db; --accent:#1d4ed8; }}
body {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; line-height: 1.45; color: var(--ink); }}
h1 {{ font-size: 16pt; margin: 18pt 0 8pt; }} h2 {{ font-size: 13pt; margin: 14pt 0 6pt; }}
p {{ margin: 0 0 8pt; text-align: justify; }} code {{ font-family: Courier New, monospace; font-size: 9.5pt; }}
figure {{ margin: 10pt 0; text-align:center; }} figure img {{ max-width:100%; height:auto; }}
figcaption {{ font-size:9pt; color:var(--muted); margin-top:4pt; }}
table {{ border-collapse:collapse; width:100%; margin:8pt 0; font-size:9pt; }}
th,td {{ border:1px solid var(--line); padding:4pt 6pt; vertical-align:top; }}
th {{ background:#f3f4f6; }} pre {{ white-space:pre-wrap; font-size:9pt; background:#f9fafb; padding:8pt; }}
.references {{ font-size:9.5pt; }} .title-block {{ text-align:center; margin-bottom:14pt; }}
.abstract {{ background:#f8fafc; border-left:3pt solid var(--accent); padding:8pt; }}
</style></head><body>
<section class="title-block"><h1>{inline(title)}</h1>
<p>Yuxiang Sun, Nan Yin<br/>School of Cybersecurity, Guangzhou Software University, Guangzhou, China</p></section>
<section class="abstract"><h2>Abstract</h2><p>{inline(abstract)}</p></section>
<section>{body_html}</section>
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
