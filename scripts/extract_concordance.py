#!/usr/bin/env python3
"""Extrahiert die DIASKEUE-Verweise aus allen Bildbaenden in eine
Konkordanz-Tabelle (CSV). Eine Zeile = eine Bildband-Seite (Muenzseite)
mit ihrem Diaskeué-Verweis.

Aufruf:  python3 extract_concordance.py [--repo PFAD] [--out CSV]
"""

import argparse
import csv
import re
import sys
from pathlib import Path

from concordance_lib import extract_bildband, is_template, parse_citation, squash

MANO_VOL_RE = re.compile(r"magnum_vol(\d+)\.xml$")
CENSUS_RE = re.compile(r"censusID=(\d+)")
FOL_FROM_PB_RE = re.compile(r"^(\d+)\s*([rv])", re.IGNORECASE)


def first(fields, key, i=0):
    vals = fields.get(key, [])
    return vals[i] if i < len(vals) else (vals[-1] if vals else "")


def value(fields, key, i=0):
    """Wie first(), aber unausgefuellte Auswahlvorlagen ("None | Image |
    Legend", "Unidentified | Antique | Modern", ...) und Platzhalter
    ("—", "-") gelten als leer."""
    v = squash(first(fields, key, i))
    if is_template(v) or v in ("—", "–", "-", "–", "."):
        return ""
    return v


def census_titles(page):
    """'ID: Titel' je Census-Link der Zelle SOURCE, DESCRIPTION, getrennt durch ' || '.
    Der Linktext ist der Census-Titel der antiken Vorlage, z. B.
    'Aureus of Augustus / Crab and Butterfly (RIC 316) (owner: G. Duchoul)'."""
    out = []
    for target, text in page["refpairs"].get("SOURCEDESCRIPTION", []):
        m = CENSUS_RE.search(target)
        title = text.lstrip("›·> ").strip()
        if m and title:
            out.append(f"{m.group(1)}: {title}")
    return " || ".join(dict.fromkeys(out))


def rows_for_volume(path):
    vol_no = int(MANO_VOL_RE.search(path.name).group(1))
    out = []
    for page in extract_bildband(path):
        f = page["fields"]
        if "DIASKEUE" not in f:
            continue  # Seite ohne Muenztabelle (Einband, Leerseite, ...)
        n_records = len(f["DIASKEUE"])
        for i in range(n_records):
            cit_raw = first(f, "DIASKEUE", i)
            cit = parse_citation(cit_raw) or {"status": "empty"}
            pbn = page["pb"]
            fm = FOL_FROM_PB_RE.match(pbn)
            mano_fol = (fm.group(1) + fm.group(2).lower()) if fm else pbn
            mano_id = f"mano-v{vol_no:02d}-f{mano_fol}" + (f"-{i+1}" if n_records > 1 else "")

            census_page = ";".join(
                CENSUS_RE.findall(" ".join(page["refs"].get("CENSUSID", []))))
            census_source = ";".join(
                CENSUS_RE.findall(" ".join(page["refs"].get("SOURCEID", [])
                                           + page["refs"].get("SOURCEDESCRIPTION", []))))
            dlc = page["refs"].get("DIASKEUELINK", [])
            dlc_url = dlc[i] if i < len(dlc) else (dlc[0] if dlc else "")

            out.append({
                "mano_id": mano_id,
                "mano_vol": vol_no,
                "mano_pb": pbn,
                "side": first(f, "OBVREV", i),
                "name_in_order": first(f, "NAMEPLACEINORDER"),
                "page_type": first(f, "PAGETYPE"),
                "legend": first(f, "LEGEND", i),
                "cit_status": cit.get("status", ""),
                "cit_raw": cit.get("raw", squash(cit_raw)),
                "dia_vol": cit.get("vol", ""),
                "dia_fols": "+".join(cit.get("fols", [])),
                "dia_pag": cit.get("pag") or "",
                "dia_no": cit.get("no", ""),
                "dlc_url": dlc_url,
                "mano_image": (page["refs"].get("DHBEFID") or [""])[0],
                "census_page": census_page,
                "census_source": census_source,
                "transcript": first(f, "DIASKEUETRANSCRIPT", i),
                "collection": first(f, "DIASKEUECOLLECTION", i),
                # --- Kommentarmaske (AP3) und Quellen-Identifizierung (AP1/AP2)
                "description": value(f, "DESCRIPTION", i),
                "comment": value(f, "COMMENT", i),
                "source_type": value(f, "SOURCETYPE", i),
                "source_title": census_titles(page),
                "source_ref": value(f, "SOURCEREF", i),
                "source_comment": value(f, "SOURCECOMMENT", i),
                "watermark": value(f, "WATERMARK"),
                "technique": value(f, "TECHNIQUE"),
                "underdrawing": value(f, "UNDERDRAWING"),
                "drawing_aids": value(f, "DRAWINGAIDS") or value(f, "DRAWINGAID"),
                "draughtsman": value(f, "DRAUGHTSMAN"),
                "scribe": value(f, "SCRIBE"),
                "remarks": value(f, "REMARKS"),
            })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--out", default=None, type=Path)
    args = ap.parse_args()

    content = args.repo / "bildbaende" / "content"
    out_path = args.out or args.repo / "concordance" / "concordance.csv"
    out_path.parent.mkdir(exist_ok=True)

    all_rows = []
    for path in sorted(content.glob("magnum_vol*.xml")):
        rows = rows_for_volume(path)
        real = sum(1 for r in rows if r["cit_status"] == "ok")
        print(f"{path.name}: {len(rows)} Verweiszeilen, {real} geparst", file=sys.stderr)
        all_rows.extend(rows)

    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)

    from collections import Counter
    counts = Counter(r["cit_status"] for r in all_rows)
    print(f"\n{len(all_rows)} Zeilen -> {out_path}")
    for status, n in counts.most_common():
        print(f"  {status or 'leer'}: {n}")


if __name__ == "__main__":
    main()
