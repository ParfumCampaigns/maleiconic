"""Rebuilds sitemap.xml from every page in this repository."""
import html, os, re, subprocess
from urllib.parse import quote
BASE = "https://maleiconic.com/"
git = lambda *a: subprocess.check_output(["git", *a], text=True)
pages = {}
for f in git("ls-files", "-z", "*.html").split("\0"):
    if not f or f.startswith(".") or not os.path.exists(f):
        continue
    if "/" not in f and f != "index.html" and os.path.exists("wiki/" + f):
        continue  # same page exists in wiki/; list that one only
    if re.match(r"google[0-9a-f]+\.html$", f) or f == "404.html":
        continue
    text = open(f, encoding="utf-8", errors="replace").read()
    if re.search(r"<meta[^>]+robots[^>]+noindex", text, re.I):
        continue
    pages[BASE + ("" if f == "index.html" else quote(f))] = git("log", "-1", "--format=%cs", "--", f).strip()
if len(pages) < 10:
    raise SystemExit("Too few pages found; sitemap left unchanged.")
rows = "".join(f"  <url><loc>{html.escape(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in sorted(pages.items()))
with open("sitemap.xml", "w", encoding="utf-8") as out:
    out.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")
print(len(pages), "pages")
