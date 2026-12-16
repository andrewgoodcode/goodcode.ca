#!/usr/bin/env python3
"""Regenerate sitemap.xml from the HTML pages in this repo.

Usage: python3 scripts/generate-sitemap.py
Run on every deploy, or by the sitemap workflow in .github/workflows/sitemap.yml.
The 404 page and the src/ build templates are excluded (robots.txt disallows
/src/; the sitemap must not advertise it). lastmod comes from the last git
commit touching each file, falling back to the file's modification time.
"""
import datetime
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://goodcode.ca"

def lastmod_for(path):
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--",
             str(path.relative_to(ROOT))],
            capture_output=True, text=True, timeout=10)
        date = out.stdout.strip()
        if out.returncode == 0 and date:
            return date
    except Exception:
        pass
    return datetime.datetime.fromtimestamp(
        path.stat().st_mtime, datetime.timezone.utc).date().isoformat()

def page_urls():
    urls = []
    for path in sorted(ROOT.rglob("index.html")):
        rel = path.relative_to(ROOT)
        if ".git" in rel.parts or rel.parts[0] == "src":
            continue
        url = "/" if str(rel.parent) == "." else "/" + str(rel.parent).replace("\\", "/") + "/"
        urls.append((url, lastmod_for(path)))
    urls.sort(key=lambda u: (u[0] != "/", u[0]))
    return urls

def main():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in page_urls():
        priority = "1.0" if url == "/" else "0.8"
        lines.append("  <url>")
        lines.append(f"    <loc>{BASE}{url}</loc>")
        lines.append(f"    <lastmod>{lastmod}</lastmod>")
        lines.append("    <changefreq>monthly</changefreq>")
        lines.append(f"    <priority>{priority}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n")
    print(f"wrote sitemap.xml with {len(page_urls())} URLs")

if __name__ == "__main__":
    main()
