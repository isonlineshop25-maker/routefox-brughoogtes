#!/usr/bin/env python3
"""Maakt brughoogtes-nl.json.gz uit een gefilterd .osm-bestand."""
import datetime, gzip, json, sys
import xml.etree.ElementTree as ET

KEEP = ("highway", "bridge", "tunnel", "name", "ref")
src, poly, out, minimum = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])


def height_tags(tags):
    return {k: v for k, v in tags.items() if k.startswith("maxheight") or k in KEEP}


def measured(tags):
    return any(k.startswith("maxheight") for k in tags)


def rings(path):
    result, ring = [], None
    for line in open(path).read().splitlines()[1:]:
        p = line.split()
        if not p:
            continue
        if p[0] == "END":
            if ring is not None:
                result.append(ring)
            ring = None
        elif ring is None:
            ring = {"hole": p[0].startswith("!"), "lonlat": []}
        else:
            ring["lonlat"].append([round(float(p[0]), 5), round(float(p[1]), 5)])
    return result


nodes, elements = {}, []
context = ET.iterparse(src, events=("start", "end"))
_, root = next(context)
for event, x in context:
    if event != "end" or x.tag not in ("node", "way"):
        continue
    tags = {t.get("k"): t.get("v") for t in x.findall("tag")}
    if x.tag == "node":
        lat, lon = float(x.get("lat")), float(x.get("lon"))
        nodes[x.get("id")] = (lat, lon)
        if measured(tags):
            elements.append({"type": "node", "id": int(x.get("id")), "lat": lat,
                             "lon": lon, "tags": height_tags(tags)})
    elif "highway" in tags and measured(tags):
        pts = [nodes[n.get("ref")] for n in x.findall("nd") if n.get("ref") in nodes]
        if pts:
            elements.append({"type": "way", "id": int(x.get("id")),
                             "tags": height_tags(tags),
                             "geometry": [{"lat": a, "lon": b} for a, b in pts]})
    root.clear()

if len(elements) < minimum:  # kapotte download: vorige versie houden
    sys.exit(f"Te weinig hoogtes ({len(elements)}); niets gepubliceerd.")
data = {"updated": datetime.date.today().isoformat(),
        "attribution": "(c) OpenStreetMap contributors, ODbL 1.0",
        "coverage": rings(poly), "elements": elements}
with gzip.open(out, "wt", encoding="utf-8") as f:
    json.dump(data, f, separators=(",", ":"))
print(f"{len(elements)} hoogtepunten")
