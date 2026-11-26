#!/usr/bin/env python3
"""Validiert die extrahierte Konkordanz gegen die Diaskeué-XMLs.

Pro Zeile mit geparster Zitation (cit_status=ok) wird geprueft:
  1. Existiert der Ziel-Band als XML?               -> dia_vol_missing
  2. Existiert das zitierte Folio (<pb>)?           -> fol_missing
  3. Steht die Absatznummer auf dem Folio           -> no_found / no_near /
     (oder im Folio-Bereich / Nachbarfolio)?           no_not_found
  4. Passt das im Bildband zitierte Transkript      -> match_ratio, verified
     per Fuzzy-Vergleich zum Text an dieser Stelle?
  5. Stimmt die Scan-Nr der DLC-URL mit dem <pb>?   -> scan_ok / scan_mismatch

Ergebnis: concordance/validation.csv + Konsolen-Zusammenfassung.

Aufruf:  python3 validate_concordance.py [--repo PFAD] [--vols 4] [--diavols 2]
"""

import argparse
import csv
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from concordance_lib import DiaVolume, norm_for_match

# alte DLC: .../escidoc:102457:3/fulltext/343 — neue DLC (Goobi):
# https://dlc.mpg.de/image/khi_escidoc_102457/343/
DLC_SCAN_RE = re.compile(r"(?:/fulltext/|khi_escidoc_\d+/)(\d+)")
DLC_ESC_RE = re.compile(r"escidoc[:_](\d+)")

VERIFIED_T = 0.80
WEAK_T = 0.60
# Abdeckung: Anteil des Bildband-Transkripts, der in Reihenfolge an der
# zitierten Diaskeué-Stelle wiederkehrt. Faengt die Faelle auf, in denen die
# Gesamt-Ratio nur wegen Rahmentext sinkt (Transkript beginnt mit "In una
# parte", die Diaskeué-Stelle mit der Absatznummer; Zitat endet mitten im Satz).
# Unverwandte Absaetze erreichen < 0.75 (gemessen an allen text_mismatch-Faellen).
COVERAGE_T = 0.85
LEAD_RE = re.compile(r"^in (una|altera|priore|posteriore|auersa)( parte)?\s+")


def coverage(transcript, window):
    """Anteil der Transkript-Zeichen, die in Reihenfolge im Fenster vorkommen."""
    t = LEAD_RE.sub("", transcript)
    if not t:
        return 0.0
    sm = SequenceMatcher(None, t, window[:len(t) + 200], autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(t)


def check_row(row, dia):
    """Liefert dict mit Pruefergebnissen fuer eine Konkordanz-Zeile."""
    res = {"check": "", "resolved_by": "", "found_scan": "", "found_fol": "",
           "match_ratio": "", "coverage": "", "pb_scan": "", "url_scan": "",
           "url_escidoc": "", "scan_check": ""}
    fols = row["dia_fols"].split("+") if row["dia_fols"] else []
    no = int(row["dia_no"]) if row["dia_no"] else None

    # 2. Zitierte Stelle aufloesen (Folio-Weg, sonst gedruckte Seite)
    keys, how = dia.resolve(fols, row["dia_pag"])
    if not keys:
        res["check"] = "target_page_missing"
        return res
    res["resolved_by"] = how
    res["pb_scan"] = keys[0]

    # 5. Fakten der DLC-URL notieren; Bewertung erfolgt in main(),
    #    sobald das erwartete escidoc-Objekt je Band bekannt ist.
    m = DLC_SCAN_RE.search(row["dlc_url"])
    e = DLC_ESC_RE.search(row["dlc_url"])
    res["url_scan"] = int(m.group(1)) if m else ""
    res["url_escidoc"] = e.group(1) if e else ""

    if no is None:
        res["check"] = "no_missing_in_citation"
        return res

    # 3. Absatznummer suchen: aufgeloeste Seiten, dann Nachbarseiten
    search = list(dict.fromkeys(
        [k for k in keys] + [n for k in keys for n in dia.around(k)]))
    hit, hit_off, near = None, None, False
    for k in search:
        if no in dia.para_nos.get(k, {}):
            hit, hit_off = k, dia.para_nos[k][no]
            near = k not in keys
            break
    if hit is None:
        res["check"] = "no_not_found"
        return res
    res["found_scan"] = hit
    res["found_fol"] = dia.info[hit]["fol"] or f"P.{dia.info[hit]['pag']}"
    res["check"] = "no_near" if near else "no_found"

    # 4. Fuzzy-Textabgleich
    transcript = norm_for_match(row["transcript"])
    if len(transcript) >= 40:
        window = norm_for_match(dia.stream_from(hit, hit_off))[:len(transcript) + 80]
        ratio = SequenceMatcher(None, transcript, window).ratio()
        cov = coverage(transcript, norm_for_match(dia.stream_from(hit, hit_off)))
        res["match_ratio"] = f"{ratio:.2f}"
        res["coverage"] = f"{cov:.2f}"
        if ratio >= VERIFIED_T:
            res["check"] = "verified"
        elif cov >= COVERAGE_T:
            res["check"] = "verified"
            res["resolved_by"] += "+coverage"
        elif ratio >= WEAK_T:
            res["check"] = "weak_match"
        else:
            res["check"] = "text_mismatch"
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--vols", default="", help="nur diese Bildbaende, z.B. '4' oder '1,4'")
    args = ap.parse_args()

    conc = args.repo / "concordance" / "concordance.csv"
    rows = list(csv.DictReader(open(conc, encoding="utf-8")))
    if args.vols:
        keep = {v.strip() for v in args.vols.split(",")}
        rows = [r for r in rows if r["mano_vol"] in keep]

    # Diaskeué-Baende laden (lazy, nur die zitierten)
    dia_cache = {}

    def get_dia(vol):
        if vol not in dia_cache:
            path = args.repo / "diaskeuebaende" / "content" / f"UBW_III_160898_vol{int(vol):02d}.xml"
            dia_cache[vol] = DiaVolume(path) if path.exists() else None
            if dia_cache[vol]:
                d = dia_cache[vol]
                print(f"  geladen: {path.name} ({len(d.keys)} Seiten, "
                      f"{len(d.by_fol)} foliiert, {len(d.by_pag)} paginiert)",
                      file=sys.stderr)
        return dia_cache[vol]

    empty = {"check": "", "resolved_by": "", "found_scan": "", "found_fol": "",
             "match_ratio": "", "coverage": "", "pb_scan": "", "url_scan": "",
             "url_escidoc": "", "scan_check": ""}
    out_rows = []
    for r in rows:
        if r["cit_status"] != "ok":
            r.update(empty | {"check": r["cit_status"]})
            out_rows.append(r)
            continue
        dia = get_dia(r["dia_vol"])
        if dia is None:
            r.update(empty | {"check": "dia_vol_missing"})
        else:
            r.update(empty | check_row(r, dia))
        out_rows.append(r)

    # DLC-URL-Bewertung: erwartetes escidoc-Objekt je Dia-Band aus den
    # Zeilen ableiten, deren URL-Scan exakt zur aufgeloesten Seite passt.
    exact = [r for r in out_rows if r["url_scan"] != "" and r["pb_scan"] != ""
             and r["url_scan"] == r["pb_scan"]]
    expected = {}
    for vol, cnt in Counter((r["dia_vol"], r["url_escidoc"]) for r in exact).items():
        expected.setdefault(vol[0], Counter())[vol[1]] = cnt
    # mind. 20 exakte Treffer, sonst ist das Objekt nicht sicher bestimmbar
    expected = {v: c.most_common(1)[0][0] for v, c in expected.items()
                if c.most_common(1)[0][1] >= 20}
    print(f"erwartete DLC-Objekte je Dia-Band: {expected}", file=sys.stderr)

    for r in out_rows:
        if r["url_scan"] == "" or r["pb_scan"] == "":
            continue
        want = expected.get(r["dia_vol"])
        if want is None:
            r["scan_check"] = "url_unverifiable(no_known_object)"
        elif r["url_escidoc"] != want:
            r["scan_check"] = f"url_wrong_object({r['url_escidoc']})"
        elif abs(r["url_scan"] - r["pb_scan"]) <= 2:
            r["scan_check"] = "scan_ok"
        else:
            r["scan_check"] = f"scan_mismatch(url={r['url_scan']},pb={r['pb_scan']})"

    out = args.repo / "concordance" / "validation.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    checked = [r for r in out_rows if r["cit_status"] == "ok"]
    print(f"\n{len(checked)} geparste Verweise geprueft -> {out}")
    for status, n in Counter(r["check"] for r in checked).most_common():
        print(f"  {status}: {n}  ({100 * n / len(checked):.1f}%)")
    scans = Counter(r["scan_check"].split("(")[0] for r in checked if r["scan_check"])
    if scans:
        print("Scan-/URL-Abgleich:", dict(scans))


if __name__ == "__main__":
    main()
