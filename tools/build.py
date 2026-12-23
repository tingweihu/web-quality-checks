"""Build the fixture-based public demonstration, not a crawl of live sites."""
import html
from pathlib import Path
from check_html import check_tree

ROOT = Path(__file__).resolve().parents[1]


def main():
    results = [("Good example", check_tree(ROOT / "fixtures" / "good")),
               ("Intentional problems", check_tree(ROOT / "fixtures" / "bad"))]
    sections = []
    for heading, report in results:
        rows = "".join(
            f"<tr><td>{html.escape(i['file'])}:{i['line']}</td><td>{html.escape(i['code'])}</td><td>{html.escape(i['detail'])}</td></tr>"
            for i in report["issues"]
        ) or '<tr><td colspan="3">No findings</td></tr>'
        sections.append(f"<section><h2>{heading}</h2><p>{report['pages_checked']} page(s), {len(report['issues'])} finding(s)</p><table><thead><tr><th>Location</th><th>Check</th><th>Detail</th></tr></thead><tbody>{rows}</tbody></table></section>")
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Web Quality Checks</title><style>
    :root{color-scheme:light;--ink:#19334a}body{font:16px/1.55 system-ui,sans-serif;color:var(--ink);background:#eef4f8;margin:0}main{margin:auto;max-width:900px;padding:2rem}h1{font-size:2.3rem;margin:.3rem 0}section{padding:1.2rem;background:white;border:1px solid #d4e1e9;border-radius:12px;margin:1.2rem 0;overflow:auto}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:.65rem;border-bottom:1px solid #d4e1e9}th{background:#e7f1f5}code{background:#dce8ee;padding:0 .3rem}.note{color:#4f6372}
    </style></head><body><main><h1>Web Quality Checks</h1><p>Offline checks of HTML language, title, form labels, image alternatives and local references.</p><p class="note">This public report uses hand-authored demonstration fixtures. It is not a scan of a live website and is not an accessibility audit.</p>""" + "".join(sections) + """<p>To check your HTML locally: <code>python tools/check_html.py ./your-site</code></p></main></body></html>"""
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
