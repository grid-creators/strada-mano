#!/usr/bin/env python3
"""Erzeugt die Daten fuer die Seite-an-Seite-Ansicht der verifizierten
Paare (concordance/paare.html): pro Beschreibungsabsatz eine Karte mit
allen zugehoerigen Muenzzeichnungen (Avers/Revers/Exemplare).

Bildquellen (IIIF):
  - DLC/Goobi:  https://dlc.mpg.de/api/v1/records/{PI}/files/images/{fn}/full/{size}/0/default.jpg
    Die Datei je Seite kommt aus dem IIIF-Manifest (concordance/goobi_manifests.json),
    die Seitenzuordnung Bildband-pb -> Goobi-Seite aus den Seitenlabels
    (concordance/goobi_bildband_pages.json). Beide Caches wurden am
    2026-07-06 geharvestet; bei Bedarf neu erzeugen (Resolver:
    https://dlc.mpg.de/resolver?identifier=<escidoc>&field=MD2_PI_DLCALT).
  - ThULB Jena als Fallback (und Primaerquelle fuer Bildbaende 13/14,
    die nicht im neuen DLC sind):
    archive-Host: /ufb/api/iiif/image/v2/{derivate}%2F{datei}/...
    dhb-Host:     /api/iiif/image/v2/{derivate}%2F{datei}/...

Aufruf:  python3 build_paare.py [--repo PFAD]
Ausgabe: concordance/paare_data.js
"""

import argparse
import csv
import json
import re
from pathlib import Path

DIA_PI = {"2": "dia2", "3": "dia3", "4": "dia4"}
IIIF = "https://dlc.mpg.de/api/v1/records/{pi}/files/images/{fn}/full/{size}/0/default.jpg"


def thulb_iiif(url, size="!420,420"):
    m = re.search(r"(archive|dhb)\.thulb\.uni-jena\.de/(?:ufb/)?rsc/viewer/"
                  r"(ufb_derivate_\d+)/([^/?\"]+\.tif)", url or "")
    if not m:
        return ""
    host, der, fn = m.groups()
    base = ("https://archive.thulb.uni-jena.de/ufb/api/iiif/image/v2" if host == "archive"
            else "https://dhb.thulb.uni-jena.de/api/iiif/image/v2")
    return f"{base}/{der}%2F{fn}/full/{size}/0/default.jpg"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    args = ap.parse_args()
    conc = args.repo / "concordance"

    man = json.load(open(conc / "goobi_manifests.json"))
    pages = json.load(open(conc / "goobi_bildband_pages.json"))
    phaidra = json.load(open(conc / "phaidra_map.json"))

    def phaidra_url(vol, scan):
        m = phaidra.get(vol, {})
        for s in (scan, scan - 1, scan + 1):
            if str(s) in m or s in m:
                return f"https://phaidra.univie.ac.at/detail/{m.get(str(s)) or m.get(s)}"
        return ""

    def dia_img(vol, scan, size="600,"):
        k = DIA_PI.get(vol)
        if not k:
            return ""
        files = man[k]["files"]
        if 0 < scan <= len(files) and files[scan - 1]:
            return IIIF.format(pi=man[k]["pi"], fn=files[scan - 1], size=size)
        return ""

    def mano_goobi(vol, pb, size="!420,420"):
        g = pages.get(str(vol))
        if g and pb in g["pages"]:
            files = man["m" + str(vol)]["files"]
            o = g["pages"][pb]
            if 0 < o <= len(files) and files[o - 1]:
                return IIIF.format(pi=g["pi"], fn=files[o - 1], size=size)
        return ""

    def mano_view(vol, pb, thulb_url):
        if thulb_url:
            return thulb_url
        g = pages.get(str(vol))
        if g and pb in g["pages"]:
            return f"https://dlc.mpg.de/image/{g['pi']}/{g['pages'][pb]}/"
        return ""

    groups, order_key = {}, {}
    for idx, r in enumerate(csv.DictReader(open(conc / "validation.csv", encoding="utf-8"))):
        if r["check"] != "verified":
            continue
        key = (r["dia_vol"], int(r["found_scan"]), int(r["dia_no"]))
        g = groups.setdefault(key, {"sides": [], "name": "", "tx": "", "cit": "", "coll": ""})
        if not g["name"] and r["name_in_order"].strip():
            g["name"] = r["name_in_order"][:60]
        if len(r["transcript"]) > len(g["tx"]):
            g["tx"] = r["transcript"][:1500]
        if not g["cit"]:
            g["cit"] = r["cit_raw"][:90]
        if not g["coll"] and r["collection"].strip() and "xxx" not in r["collection"]:
            g["coll"] = r["collection"][:80]
        side = (r["side"] or "")[:1].upper()
        gi = mano_goobi(int(r["mano_vol"]), r["mano_pb"])
        ti = thulb_iiif(r["mano_image"])
        g["sides"].append({
            "s": side if side in "OR" else "",
            "id": r["mano_id"], "v": int(r["mano_vol"]), "pb": r["mano_pb"],
            "leg": r["legend"][:70],
            "img": ti or gi, "fb": gi if (gi and ti) else "",
            "view": mano_view(int(r["mano_vol"]), r["mano_pb"], r["mano_image"]),
        })
        if key not in order_key:
            order_key[key] = (int(r["mano_vol"]), idx)

    out = []
    for key in sorted(groups, key=lambda k: order_key[k]):
        dv, scan, no = key
        g = groups[key]
        g["sides"].sort(key=lambda s: {"O": 0, "R": 1, "": 2}[s["s"]])
        out.append({
            "dv": dv, "scan": scan, "no": no,
            "dview": (f"https://dlc.mpg.de/image/{man[DIA_PI[dv]]['pi']}/{scan}/"
                      if dv in DIA_PI else ""),
            "dph": phaidra_url(dv, scan),
            "dimg": dia_img(dv, scan), **g,
        })

    (conc / "paare_data.js").write_text(
        "window.PAARE=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";",
        encoding="utf-8")
    n_sides = sum(len(p["sides"]) for p in out)
    print(f"{len(out)} Paare, {n_sides} Muenzseiten -> {conc / 'paare_data.js'}")


if __name__ == "__main__":
    main()
