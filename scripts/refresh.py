#!/usr/bin/env python3
"""Render ADA Floor's public site into Markdown + JSON for the open catalog repo.

Page list is derived from the live WordPress sitemap (wp-sitemap.xml), so new
articles, market pages and language pages join the mirror automatically.
Only reads public pages; writes files under the given output directory in the
repo layout (catalogue/... and data/...). Every file carries the source URL and
fetch date so each line can be re-checked.
"""
import urllib.request
import re
import html
import json
import sys
import os
import datetime

SITE = "https://adafloorprojects.com"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
TODAY = datetime.date.today().isoformat()

PROJECTS = [
    "/banyan-tree-huangshan/", "/banyan-tree-nanjing/", "/banyan-tree-yangshuo/", "/doubletree-wuxi/",
    "/fairmont-peace-hotel-shanghai/", "/four-seasons-guangzhou/", "/four-seasons-shanghai/",
    "/hilton-garden-inn-hengqin/", "/intercontinental-qinhuangdao/", "/marriott-shanghai-pudong/",
    "/ritz-carlton-hong-kong/", "/ritz-carlton-shanghai-pudong/", "/rosewood-guangzhou/",
    "/royal-pacific-hong-kong/", "/sheraton-huangyan/", "/w-shanghai-the-bund/", "/waldorf-astoria-shanghai/",
]

# Section index pages that stay as grouped overview files (stable repo layout).
GROUPS = {
    "constructions.md": "/construction/",
    "specifications.md": "/specifications/",
    "applications.md": "/applications/",
    "markets.md": "/markets/",
    "projects.md": "/projects/",
    "company.md": "/about/",
}

LANG_ROOTS = {"/de/", "/es/", "/fr/", "/it/", "/ja/", "/ko/", "/ms/", "/pt/",
              "/zh-hans/", "/zh-hant/"}


def fetch(path, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(SITE + path, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
    raise last


def strip_tags(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def table_to_md(tbl):
    rows = []
    for tr in re.findall(r"<tr.*?</tr>", tbl, re.S | re.I):
        cells = [strip_tags(c) for c in re.findall(r"<t[hd].*?>(.*?)</t[hd]>", tr, re.S | re.I)]
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    out = ["| " + " | ".join((r + [""] * width)[:width]) + " |" for r in rows]
    out.insert(1, "| " + " | ".join(["---"] * width) + " |")
    return "\n".join(out)


def main_content(doc):
    start = doc.find("<section")
    end = doc.find("<footer")
    body = doc[start:end] if start != -1 else doc
    body = re.sub(r"<script.*?</script>", "", body, flags=re.S | re.I)
    body = re.sub(r"<style.*?</style>", "", body, flags=re.S | re.I)
    body = re.sub(r"<table.*?</table>", lambda m: "\n@@TABLE@@" + table_to_md(m.group(0)) + "\n", body, flags=re.S | re.I)
    lines = []
    for m in re.finditer(r"<(h[1-4]|p|li)\b[^>]*>(.*?)</\1>", body, re.S | re.I):
        kind, raw = m.group(1).lower(), m.group(2)
        txt = strip_tags(raw)
        if not txt:
            continue
        if kind == "li":
            lines.append("- " + txt)
        elif kind == "p":
            lines.append(txt)
        else:
            lines.append("#" * int(kind[1]) + " " + txt)
    out, seen = [], set()
    for l in lines:
        if l.startswith("- ") and l in seen:
            continue
        seen.add(l)
        out.append(l)
    text = "\n\n".join(out)
    tables = re.findall(r"@@TABLE@@((?:\|.*\n?)+)", body)
    if tables:
        text += "\n\n## Tables on this page\n\n" + "\n\n".join(t.strip() for t in tables)
    return text


def page_markdown(path):
    doc = fetch(path)
    m = re.search(r"<title>(.*?)</title>", doc, re.S)
    title = strip_tags(m.group(1)) if m else path
    d = re.search(r'<meta name="description" content="(.*?)"', doc)
    desc = html.unescape(d.group(1)) if d else ""
    return title, desc, main_content(doc)


def sitemap_paths():
    index = fetch("/wp-sitemap.xml")
    subs = re.findall(r"<loc>([^<]+)</loc>", index)
    urls = []
    for s in subs:
        path = s.replace(SITE, "")
        try:
            doc = fetch(path)
        except Exception as exc:
            print("SITEMAP FAILED", path, exc)
            continue
        for u in re.findall(r"<loc>([^<]+)</loc>", doc):
            p = u.replace(SITE, "")
            if p not in urls:
                urls.append(p)
    return urls


def slug_of(path):
    if path in ("/", ""):
        return "home"
    return path.strip("/").replace("/", "_")


def lang_of(path):
    if path == "/ar/" or path.startswith("/ar/"):
        return "ar"
    if path in LANG_ROOTS:
        return path.strip("/")
    return "en"


def bucket_of(path):
    if path == "/" or path in LANG_ROOTS:
        return "other"
    if lang_of(path) == "ar":
        return "ar"
    return "pages"


def run(outdir):
    paths = sitemap_paths()
    print("SITEMAP URLS:", len(paths))
    os.makedirs("%s/catalogue" % outdir, exist_ok=True)
    os.makedirs("%s/catalogue/pages" % outdir, exist_ok=True)
    os.makedirs("%s/catalogue/ar" % outdir, exist_ok=True)
    os.makedirs("%s/catalogue/other" % outdir, exist_ok=True)
    os.makedirs("%s/data" % outdir, exist_ok=True)

    index, failed = [], []
    for p in paths:
        try:
            title, desc, md = page_markdown(p)
        except Exception as exc:
            failed.append((p, str(exc)))
            print("%-58s FAILED %s" % (p, exc))
            continue
        bucket = bucket_of(p)
        with open("%s/catalogue/%s/%s.md" % (outdir, bucket, slug_of(p)), "w") as f:
            f.write("<!-- source: %s%s | fetched: %s | generated by scripts/refresh.py, do not hand-edit -->\n\n" % (SITE, p, TODAY))
            f.write(md + "\n")
        h1 = re.search(r"^# (.*)$", md, re.M)
        index.append({"path": p, "url": SITE + p, "title": title, "meta_description": desc,
                      "h1": h1.group(1) if h1 else "", "lang": lang_of(p),
                      "is_project_page": p in PROJECTS})
        print("%-58s %6d chars" % (p, len(md)))

    # Grouped section overview files (stable names the repo already ships).
    for fname, root in GROUPS.items():
        try:
            title, desc, md = page_markdown(root)
        except Exception as exc:
            failed.append((root, str(exc)))
            print("GROUP %s FAILED %s" % (fname, exc))
            continue
        with open("%s/catalogue/%s" % (outdir, fname), "w") as f:
            f.write("<!-- source: %s%s | fetched: %s | generated by scripts/refresh.py, do not hand-edit -->\n\n" % (SITE, root, TODAY))
            f.write(md + "\n")

    with open("%s/data/pages.json" % outdir, "w") as f:
        json.dump({"site": SITE, "generated": TODAY, "count": len(index),
                   "pages": [{"path": e["path"], "url": e["url"]} for e in index],
                   "failed": [p for p, _ in failed]}, f, ensure_ascii=False, indent=1)
    with open("%s/data/site-fetch-index.json" % outdir, "w") as f:
        json.dump({"site": SITE, "generated": TODAY, "pages": index,
                   "failed": [f for f, _ in failed]}, f, ensure_ascii=False, indent=1)
    proj = [e for e in index if e["path"] in PROJECTS and e["lang"] == "en"]
    with open("%s/data/projects.json" % outdir, "w") as f:
        json.dump({"site": SITE, "generated": TODAY, "count": len(proj), "projects": proj},
                  f, ensure_ascii=False, indent=1)

    if failed:
        print("FAILED PAGES:", len(failed))
    print("DONE:", len(index), "pages mirrored")
    return index


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else ".")
