"""Parse crawled DSR Part 8 record-definition pages into JSON.

Usage: python3 -I scripts/dsr_records_to_json.py <crawl-dir> <out.json>
The crawl dir holds one .md file per record page (text export of dsr8.ddex.net).
"""
import json, os, re, sys

src, out = sys.argv[1], sys.argv[2]
records = []
for f in sorted(os.listdir(src)):
    if not f.endswith(".md"):
        continue
    text = open(os.path.join(src, f), errors="ignore").read()
    m = re.search(r"^TITLE: [\d.]+ (\w+(?:\.\d+)?) [—–-] (.+)$", text, re.M)
    if not m or "Cell Name" not in text:
        continue
    rid, title = m.group(1), m.group(2).strip()
    url = text.splitlines()[0].replace("URL: ", "")
    body = text.split("\n", 3)[3]
    intro = body.split("Cell Name")[0]
    intro = re.sub(r"^#+ .*$", "", intro, flags=re.M)
    intro = " ".join(l.strip(" |") for l in intro.splitlines() if l.strip(" |")).strip()
    table = body.split("Example", 1)[1]
    table = table.split("# Search")[0]
    rows = re.split(r"\n \| \n", "\n" + table)
    cells = []
    for row in rows:
        parts = [p.strip() for p in re.split(r" \| \n", row)]
        parts = [p for p in parts if p != ""]
        if len(parts) < 5 or not re.match(r"^\d+", parts[0]):
            continue
        n = re.match(r"^(\d+)", parts[0]).group(1)
        name = parts[1].strip("`")
        rest = parts[2:]
        # rest = definition, type, moc, example (example may be missing)
        if len(rest) >= 4:
            d, t, moc, ex = rest[0], rest[1], rest[2], " ".join(rest[3:])
        else:
            d, t, moc, ex = rest[0], rest[1], rest[2] if len(rest) > 2 else "", ""
        cells.append({"n": int(n), "name": name, "definition": re.sub(r"\s*\n\s*", " ", d),
                      "type": t, "moc": moc.split()[0] if moc else "", "example": ex.strip()})
    if cells:
        records.append({"id": rid, "title": title, "url": url, "intro": intro, "cells": cells})
json.dump(records, open(out, "w"), indent=1, ensure_ascii=False)
print(len(records), "records,", sum(len(r["cells"]) for r in records), "cells")
