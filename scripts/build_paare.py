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
from datetime import date
from pathlib import Path

from coin_refs import parse_refs

DIA_PI = {"2": "dia2", "3": "dia3", "4": "dia4"}
# Census-Datenbank laeuft heute auf fylr; die alte Form
# census.bbaw.de/easydb/censusID=<ID> leitet auf einen Fehler (HTTP 400).
# Zitierform laut Datensatz selbst: https://database.census.de/detail/<CensusID>
# (die alten 8-stelligen IDs gelten weiter; geprueft am 26.11.2026 mit 10171094)
CENSUS = "https://database.census.de/detail/{}"
SOURCE_TYPES = {"antique": "Antique", "antiquen": "Antique", "antiqu": "Antique",
                "uantique": "Antique", "unidentified": "Unidentified",
                "unidentifiedn": "Unidentified", "modern": "Modern",
                "antique modern": "Antique/Modern"}


def census_pairs(row):
    """[(id, Titel)] der antiken Vorlagen einer Zeile; Titel aus dem Linktext
    im Bildband-XML, IDs ohne Titel aus SOURCE, ID."""
    out = {}
    for part in filter(None, row.get("source_title", "").split(" || ")):
        cid, _, title = part.partition(": ")
        out.setdefault(cid.strip(), title.strip())
    for cid in filter(None, row.get("census_source", "").split(";")):
        out.setdefault(cid.strip(), "")
    return list(out.items())


def add_unique(lst, val):
    if val and val not in lst:
        lst.append(val)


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
    check_path = conc / "coin_refs_check.json"
    checked = json.loads(check_path.read_text()) if check_path.exists() else {}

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
        g = groups.setdefault(key, {"sides": [], "name": "", "tx": "", "cit": "", "coll": "",
                                    "src": [], "refs": [], "styp": [], "scom": [], "com": []})
        if not g["name"] and r["name_in_order"].strip():
            g["name"] = r["name_in_order"][:60]
        if len(r["transcript"]) > len(g["tx"]):
            g["tx"] = r["transcript"][:1500]
        if not g["cit"]:
            g["cit"] = r["cit_raw"][:90]
        if not g["coll"] and r["collection"].strip() and "xxx" not in r["collection"]:
            g["coll"] = r["collection"][:80]
        # Antike Vorlage (AP1) und Typ-Referenzen (AP2), je Beschreibung vereinigt
        for cid, title in census_pairs(r):
            hit = next((x for x in g["src"] if x["c"] == cid), None)
            if hit is None:
                g["src"].append({"c": cid, "t": title, "u": CENSUS.format(cid)})
            elif title and not hit["t"]:
                hit["t"] = title
        for x in parse_refs(r["source_ref"]):
            if any(y["l"] == x["label"] for y in g["refs"]):
                continue
            c = checked.get(x.get("id", ""))
            g["refs"].append({"s": x["sys"], "l": x["label"], "u": x.get("url", ""),
                              "ok": (None if c is None else int(bool(c.get("ok"))))})
        add_unique(g["styp"], SOURCE_TYPES.get(r["source_type"].strip().lower(), r["source_type"]))
        add_unique(g["scom"], r["source_comment"])
        add_unique(g["com"], r["comment"])
        side = (r["side"] or "")[:1].upper()
        gi = mano_goobi(int(r["mano_vol"]), r["mano_pb"])
        ti = thulb_iiif(r["mano_image"])
        g["sides"].append({
            "s": side if side in "OR" else "",
            "id": r["mano_id"], "v": int(r["mano_vol"]), "pb": r["mano_pb"],
            "leg": r["legend"][:70],
            "img": ti or gi, "fb": gi if (gi and ti) else "",
            "view": mano_view(int(r["mano_vol"]), r["mano_pb"], r["mano_image"]),
            # Kommentarmaske (AP3): nur gefuellte Felder ausgeben
            **{k: v for k, v in {
                "cp": CENSUS.format(r["census_page"].split(";")[0]) if r["census_page"] else "",
                "desc": r["description"][:300],
                "wm": r["watermark"], "ud": r["underdrawing"], "da": r["drawing_aids"],
                "tq": "" if r["technique"] == "Standard" else r["technique"],
                "dm": r["draughtsman"], "sc": r["scribe"], "rem": r["remarks"][:400],
            }.items() if v},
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

    for p in out:          # leere Listen weglassen, haelt die Datei klein
        for k in ("src", "refs", "styp", "scom", "com"):
            if not p[k]:
                del p[k]
    meta = {"stand": date.today().isoformat(),
            "paare": len(out), "seiten": sum(len(p["sides"]) for p in out),
            "mit_vorlage": sum(1 for p in out if p.get("src")),
            "mit_typlink": sum(1 for p in out if any(x["u"] for x in p.get("refs", [])))}
    (conc / "paare_data.js").write_text(
        "window.PAARE_META=" + json.dumps(meta, ensure_ascii=False) + ";\n"
        "window.PAARE=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";",
        encoding="utf-8")
    n_sides = sum(len(p["sides"]) for p in out)
    print(f"{len(out)} Paare, {n_sides} Muenzseiten, {meta['mit_vorlage']} mit Census-Vorlage, "
          f"{meta['mit_typlink']} mit Typ-Link -> {conc / 'paare_data.js'}")


if __name__ == "__main__":
    main()
