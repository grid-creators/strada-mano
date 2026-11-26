#!/usr/bin/env python3
"""Erzeugt die eingebetteten Daten des Konkordanz-Dashboards
(concordance/dashboard.html, `window.STRADA`) aus den Pipeline-Ergebnissen,
damit Dashboard und Paare-Ansicht denselben Datenstand zeigen.

Eine Zeile je Bildband-Seite; Kategorie `b`:
  ok    verifizierter Verweis (validation.csv: check = verified)
  prob  beanstandeter Verweis, zur Durchsicht (review_list.csv)
  sug   ohne Verweis, aber mit Kandidaten (suggestions.csv)
  ni    redaktionell als "ohne Diaskeué-Gegenstück" markiert
  off   offen (leer, Vorlage, nur Band eingetragen)

Aufruf:  python3 build_dashboard.py [--repo PFAD]
Reihenfolge: extract -> validate -> suggest_links -> build_paare -> build_dashboard
"""

import argparse
import csv
import json
import re
from datetime import date
from pathlib import Path

DIA_PI = {"2": "dia2", "3": "dia3", "4": "dia4"}
THULB_ARCHIVE = "https://archive.thulb.uni-jena.de/ufb/rsc/viewer/"
FIELDS = ["id", "v", "pb", "side", "name", "legend", "b", "ck", "loc", "ratio", "img",
          "dlc", "mdlc", "ph", "s1", "s2", "s3", "hint"]
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


def loc_of(r):
    if not r["dia_vol"]:
        return ""
    parts = [f"Dia {r['dia_vol']}"]
    if r["dia_fols"]:
        parts.append("fol. " + r["dia_fols"].replace("+", "–"))
    if r["dia_pag"]:
        parts.append(f"p. {r['dia_pag']}")
    if r["dia_no"]:
        parts.append(f"no. {r['dia_no']}")
    if r["found_scan"]:
        parts.append(f"Scan {r['found_scan']}")
    return " · ".join(parts)


def hint_of(rv):
    if not rv:
        return ""
    h, best = rv["hinweis"], rv["bester_textfund"]
    if h.startswith("FALSCHER"):
        return f"{h} — {best}" if best else h
    return f"Textfund: {best}" if best else h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--in-dir", type=Path, default=None,
                    help="CSV-Verzeichnis (Standard: concordance/); fuer Tests")
    ap.add_argument("--json-only", type=Path, default=None,
                    help="nur die Daten als JSON hierhin schreiben, HTML unveraendert")
    args = ap.parse_args()
    conc = args.repo / "concordance"
    src = args.in_dir or conc

    man = json.load(open(conc / "goobi_manifests.json"))
    pages = json.load(open(conc / "goobi_bildband_pages.json"))
    phaidra = json.load(open(conc / "phaidra_map.json"))
    review = {r["mano_id"]: r for r in csv.DictReader(open(src / "review_list.csv", encoding="utf-8"))}
    sugg = {r["mano_id"]: r for r in csv.DictReader(open(src / "suggestions.csv", encoding="utf-8"))}

    def ph_id(vol, scan):
        m = phaidra.get(vol, {})
        for s in (scan, scan - 1, scan + 1):
            if str(s) in m:
                return m[str(s)]
        return ""

    rows = []
    for r in csv.DictReader(open(src / "validation.csv", encoding="utf-8")):
        mid, ck = r["mano_id"], r["check"]
        if ck == "verified":
            b = "ok"
        elif mid in review:
            b = "prob"
        elif mid in sugg:
            b = "sug"
        elif ck == "not_identified":
            b = "ni"
        else:
            b = "off"
        side = (r["side"] or "")[:1].upper()
        img = r["mano_image"]
        img = img[len(THULB_ARCHIVE):] if img.startswith(THULB_ARCHIVE) else img
        g = pages.get(r["mano_vol"])
        mdlc = f"{g['pi']}/{g['pages'][r['mano_pb']]}/" if g and r["mano_pb"] in g["pages"] else ""
        dlc = ph = ""
        if b == "ok":
            scan = int(r["found_scan"])
            if r["dia_vol"] in DIA_PI:
                dlc = f"{man[DIA_PI[r['dia_vol']]]['pi']}/{scan}/"
            ph = ph_id(r["dia_vol"], scan)
        s = sugg.get(mid, {}) if b == "sug" else {}
        rows.append([mid, int(r["mano_vol"]), r["mano_pb"], side if side in "OR" else "",
                     r["name_in_order"], r["legend"][:70], b, ck,
                     loc_of(r) if b in ("ok", "prob") or ck == "partial" else "",
                     r["match_ratio"], img, dlc, mdlc, ph,
                     s.get("vorschlag_1", ""), s.get("vorschlag_2", ""), s.get("vorschlag_3", ""),
                     hint_of(review.get(mid)) if b == "prob" else ""])

    data = {"fields": FIELDS, "rows": rows}
    if args.json_only:
        args.json_only.write_text(json.dumps(data, ensure_ascii=False))
        return
    html_path = conc / "dashboard.html"
    html = html_path.read_text(encoding="utf-8")
    payload = "<script>window.STRADA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";</script>"
    html, n = re.subn(r"<script>window\.STRADA=.*?;</script>", lambda _: payload, html, count=1, flags=re.S)
    assert n == 1, "Datenblock window.STRADA nicht gefunden"
    d = date.today()
    html = re.sub(r"Datenstand \d{1,2}\. \w+ \d{4}", f"Datenstand {d.day}. {MONTHS[d.month - 1]} {d.year}", html)
    html_path.write_text(html, encoding="utf-8")
    from collections import Counter
    print(dict(Counter(r[6] for r in rows)), "->", html_path)


if __name__ == "__main__":
    main()
