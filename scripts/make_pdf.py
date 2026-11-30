"""Genera un PDF por cada tema de docs/*.md (requiere: pip install markdown, y wkhtmltopdf instalado).

Uso:  python scripts/make_pdf.py
Los PDF se guardan en docs/pdf/ y se publican junto con la web.
"""
import re, subprocess, tempfile, pathlib, markdown

DOCS = pathlib.Path(__file__).resolve().parent.parent / "docs"
CSS = """
body{font-family:"Liberation Sans","DejaVu Sans",Arial,sans-serif;font-size:10.5pt;line-height:1.5;color:#18202f}
.cover{padding-top:200px;page-break-after:always}.cover h1{font-size:34pt;color:#3f5f9c;line-height:1.15;margin:0 0 10px}.cover p{font-size:13pt;color:#586378}
.toc{page-break-after:always}.toc li{font-size:12pt;margin:7px 0}
h2{font-size:19pt;color:#3f5f9c;border-bottom:2px solid #a8c2ec;padding-bottom:4px;margin:26px 0 12px}
h3{font-size:13pt;margin:18px 0 6px}
code{font-family:"DejaVu Sans Mono",monospace;font-size:8.8pt;background:#eef2f9;padding:0 3px}
pre{background:#121a2b;color:#dfe7f6;padding:9px 11px;font-size:8.3pt;line-height:1.4;white-space:pre-wrap;word-wrap:break-word;page-break-inside:avoid}
pre code{background:none;color:#dfe7f6;padding:0;font-size:8.3pt}
table{border-collapse:collapse;width:100%;font-size:9.3pt;margin:8px 0;page-break-inside:avoid}
th,td{border:1px solid #c9d2e6;padding:4px 7px;text-align:left;vertical-align:top}th{background:#eef2f9}
.admonition{border-left:4px solid #3f5f9c;background:#f3f6fb;padding:6px 12px;margin:10px 0;page-break-inside:avoid}
.admonition.warning{border-color:#a8670f}.admonition.danger{border-color:#b23a48}.admonition.tip{border-color:#2f7d5b}
.admonition-title{font-weight:bold;margin:0 0 3px}
"""

for md_file in sorted(DOCS.glob("*.md")):
    if md_file.stem == "index":
        continue
    text = md_file.read_text(encoding="utf-8")
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    text = re.sub(r"^# .+\n", "", text, count=1, flags=re.M)
    text = re.sub(r"^\[Descargar PDF\].*\n", "", text, flags=re.M)
    body = markdown.markdown(text, extensions=["admonition", "fenced_code", "tables"])
    toc = "".join(f"<li>{t}</li>" for t in re.findall(r"<h2>(.*?)</h2>", body))
    page = (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="cover"><h1>{title}</h1><p>Apuntes de Laravel</p></div>'
            f'<div class="toc"><h2>Contenidos</h2><ol>{toc}</ol></div>{body}</body></html>')
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(page)
    out = DOCS / "pdf" / f"{md_file.stem}.pdf"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["wkhtmltopdf", "--quiet", "--enable-local-file-access", "--page-size", "A4",
                    "--margin-top", "18mm", "--margin-bottom", "18mm",
                    "--margin-left", "18mm", "--margin-right", "18mm", f.name, str(out)],
                   check=False, stderr=subprocess.DEVNULL)
    print("PDF:", out.name)
