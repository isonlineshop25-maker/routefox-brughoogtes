#!/usr/bin/env python3
"""Maakt index.json: welke landbestanden er zijn en welk gebied ze dekken."""
import gzip, json, pathlib

base = "https://github.com/isonlineshop25-maker/routefox-brughoogtes/releases/download/hoogtes/"
countries = []
for path in sorted(pathlib.Path("files").glob("brughoogtes-*.json.gz")):
    code = path.name[len("brughoogtes-"):-len(".json.gz")]
    if code == "nl":  # oude naam, zelfde inhoud als netherlands
        continue
    with gzip.open(path, "rt", encoding="utf-8") as f:
        d = json.load(f)
    points = [p for r in d["coverage"] if not r["hole"] for p in r["lonlat"]]
    countries.append({"country": code, "url": base + path.name, "updated": d["updated"],
                      "bytes": path.stat().st_size, "count": len(d["elements"]),
                      "bbox": [min(p[0] for p in points), min(p[1] for p in points),
                               max(p[0] for p in points), max(p[1] for p in points)],
                      "coverage": d["coverage"]})
json.dump({"countries": countries}, open("index.json", "w"), separators=(",", ":"))
for c in countries:
    print(c["country"], c["count"], c["bytes"])
