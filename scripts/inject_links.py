#!/usr/bin/env python3
"""Phase 2: Schreibt die verifizierten Konkordanz-Links in beide XML-Bestaende.

Diaskeué-Seite (pro verifiziertem Beschreibungsabsatz):
  - xml:id auf dem Metadaten-<note> des Absatzes: dia-vNN-sSCAN-parNO
  - MANO ID - OBVERSE/REVERSE: Boilerplate-<ref> wird durch echte Verweise
    ersetzt (Ziel: persistente ThULB-Bild-URL, cRef: mano-Anker).

Bildband-Seite (pro verifizierter Muenzseite):
  - xml:id + corresp auf dem <pb>: mano-vNN-fFOL -> Diaskeué-Anker
  - DIASKEUÈ-Link-URLs, die aufs falsche DLC-Objekt oder den falschen Scan
    zeigen, werden aus der Konkordanz regeneriert (nur Baende mit gesichertem
    DLC-Objekt).

Alle Aenderungen sind stringbasiert (minimale Diffs) und idempotent.

Aufruf:  python3 inject_links.py [--repo PFAD] [--dry-run]
"""

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

MIN_URL_SUPPORT = 20

PB_TAG_RE = re.compile(r'<pb\b[^>]*?\bn="([^"]*)"[^>]*?/>')
NOTE_TAG_RE = re.compile(r"<note\b[^>]*?type=['\"]editorial['\"][^>]*>")
BLOCK_PAR_RE = re.compile(r"Metadata for upcoming paragraph\s*(\d+)")
SCAN_RE = re.compile(r"Scan\s*(\d+)", re.IGNORECASE)
XMLID_RE = re.compile(r'xml:id="([^"]+)"')


def norm_side(s):
    s = (s or "").lower()
    if "obv" in s:
        return "OBVERSE"
    if "rev" in s or s.strip() == "everse":
        return "REVERSE"
    return ""


def fol_from_pb(pbn):
    m = re.match(r"^([0-9-]+)\s*([rv])", pbn)
    return (m.group(1) + m.group(2)) if m else pbn.replace(" ", "")


def apply_edits(text, edits):
    """edits: Liste (start, end, ersatz) — rueckwaerts anwenden."""
    for start, end, repl in sorted(edits, key=lambda e: -e[0]):
        text = text[:start] + repl + text[end:]
    return text


# ------------------------------------------------------------- Diaskeué

def dia_blocks(text):
    """Alle Metadaten-Bloecke: (start, ende, par_no, scan, vorhandene_id)."""
    pbs = [(m.start(), int(sm.group(1)))
           for m in PB_TAG_RE.finditer(text)
           if (sm := SCAN_RE.search(m.group(1)))]
    blocks = []
    for m in NOTE_TAG_RE.finditer(text):
        end = text.find("</note>", m.end())
        if end < 0:
            continue
        pm = BLOCK_PAR_RE.search(text, m.end(), min(m.end() + 400, end))
        if not pm:
            continue
        scan = 0
        for pos, s in pbs:
            if pos < m.start():
                scan = s
            else:
                break
        idm = XMLID_RE.search(m.group(0))
        blocks.append({"start": m.start(), "tag_end": m.end(), "end": end,
                       "par": int(pm.group(1)), "scan": scan,
                       "id": idm.group(1) if idm else None})
    return blocks


def fill_mano_cell(text, block, side, refs):
    """Edit fuer die MANO ID-Zelle (OBVERSE/REVERSE) innerhalb des Blocks:
    ersetzt den kompletten bisherigen Zellinhalt (Hinweis-Kommentar +
    saemtliche <ref>s) durch die neuen Verweise — dadurch idempotent.
    Liefert (start, end, ersatz) oder None."""
    seg = text[block["tag_end"]:block["end"]]
    lm = re.search(rf"MANO\s+ID\s*[-–—]\s*{side}", seg)
    if not lm:
        return None
    cm = re.search(r"<cell\b[^>]*>.*?</cell>", seg[lm.end():], re.DOTALL)
    if not cm:
        return None
    # innerhalb der Wert-Zelle: vom optionalen Kommentar/erstem <ref>
    # bis zum LETZTEN </ref> (greedy); Fallback: xxxxx-Platzhalter
    # (Zellen aus convert_gotha.py enthalten keinen Boilerplate-<ref>)
    im = re.search(r"(?:<!--.*?-->\s*)?<ref\b.*</ref>", cm.group(0), re.DOTALL)
    if not im:
        im = re.search(r"x{3,}", cm.group(0))
    if not im:
        return None
    new = "<lb/>\n                                        ".join(
        (f'<ref cRef="{r["anchor"]}" ' if r["anchor"] else "<ref ")
        + f'target="{r["target"]}">{r["label"]}</ref>'
        for r in refs)
    start = block["tag_end"] + lm.end() + cm.start() + im.start()
    end = block["tag_end"] + lm.end() + cm.start() + im.end()
    return (start, end, new)


# ------------------------------------------------------------- Hauptlauf

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    val = args.repo / "concordance" / "validation.csv"
    rows = [r for r in csv.DictReader(open(val, encoding="utf-8"))
            if r["check"] == "verified"]
    stats = Counter()
    warnings = []

    # Die alte DLC (dlc.mpdl.mpg.de, escidoc-URLs) ist auf einen Goobi-
    # Viewer unter dlc.mpg.de migriert; der Redirect-Resolver verliert die
    # Seitenangabe. Seitengenaues Schema: /image/{PI}/{Scan}/ — die Goobi-
    # Seitennummer entspricht 1:1 unserer Scan-Nummer (Seitenlabels der
    # Records tragen die identische "fol. .. | P. .. | Scan N"-Signatur).
    # PIs ermittelt ueber https://dlc.mpg.de/resolver?identifier=<escidoc>
    # &field=MD2_PI_DLCALT (Diaskeué-Multivolume: escidoc 102454).
    GOOBI_DIA_PI = {
        "2": "khi_escidoc_102457",
        "3": "khi_escidoc_116617",
        "4": "khi_escidoc_114757",
        # Baende 1, 5, 6, 7, 8 sind (Stand 2026-07) nicht im neuen DLC.
    }
    url_base = GOOBI_DIA_PI
    print(f"Goobi-PIs je Dia-Band: {url_base}", file=sys.stderr)

    # Bildband-Seiten mit mehrdeutiger pb-Nummer: kein cRef-Anker moeglich
    dup_pb = set()
    for p in {args.repo / "bildbaende" / "content" / f"magnum_vol{int(r['mano_vol']):02d}.xml"
              for r in rows}:
        cnt = Counter(m.group(1) for m in PB_TAG_RE.finditer(
            p.read_text(encoding="utf-8", newline="")))
        vol = re.search(r"vol(\d+)", p.name).group(1)
        dup_pb.update((str(int(vol)), n) for n, c in cnt.items() if c > 1)

    # ---------------- Pass 1: Diaskeué — Anker setzen, Backlinks fuellen
    # Gruppen: (dia_vol, found_scan, no) -> Zeilen (Avers/Revers/Exemplare)
    groups = defaultdict(list)
    for r in rows:
        groups[(r["dia_vol"], int(r["found_scan"]), int(r["dia_no"]))].append(r)

    anchor_of_row = {}   # id(row-dict) -> dia-Ankername
    for vol in sorted({v for v, _, _ in groups}, key=int):
        path = (args.repo / "diaskeuebaende" / "content"
                / f"UBW_III_160898_vol{int(vol):02d}.xml")
        text = path.read_text(encoding="utf-8", newline="")
        blocks = dia_blocks(text)
        edits = []
        block_anchor = {}    # blockindex -> vergebene id

        for (gvol, scan, no), grows in sorted(groups.items()):
            if gvol != vol:
                continue
            cand = [i for i, b in enumerate(blocks)
                    if b["par"] == no and abs(b["scan"] - scan) <= 1]
            if len(cand) > 1:  # exakter Scan gewinnt
                exact = [i for i in cand if blocks[i]["scan"] == scan]
                cand = exact or cand
            if not cand:
                stats["dia_block_not_found"] += len(grows)
                warnings.append(f"kein Metadatenblock: Dia {vol} Scan {scan} par {no} "
                                f"({', '.join(r['mano_id'] for r in grows)})")
                continue
            if len(cand) > 1:
                stats["dia_block_ambiguous"] += len(grows)
                warnings.append(f"mehrdeutig: Dia {vol} Scan {scan} par {no}")
                continue
            bi = cand[0]
            b = blocks[bi]
            if bi in block_anchor:
                anchor = block_anchor[bi]
            elif b["id"]:
                anchor = b["id"]          # idempotent: vorhandene id nutzen
                block_anchor[bi] = anchor
            else:
                anchor = f"dia-v{int(vol):02d}-s{b['scan']}-par{no}"
                block_anchor[bi] = anchor
                edits.append((b["start"] + len("<note"), b["start"] + len("<note"),
                              f' xml:id="{anchor}"'))
                stats["dia_anchor_set"] += 1
            for r in grows:
                anchor_of_row[id(r)] = anchor

            # Backlinks je Seitigkeit
            for side in ("OBVERSE", "REVERSE"):
                srows = [r for r in grows if norm_side(r["side"]) == side]
                if not srows:
                    continue
                refs = []
                for r in srows:
                    fol = fol_from_pb(r["mano_pb"])
                    unique = (r["mano_vol"], r["mano_pb"]) not in dup_pb
                    refs.append({
                        "anchor": f"mano-v{int(r['mano_vol']):02d}-f{fol}" if unique else None,
                        "target": r["mano_image"],
                        "label": f"MANO Vol. {int(r['mano_vol']):02d}, fol. {r['mano_pb']}",
                    })
                e = fill_mano_cell(text, b, side, refs)
                if e:
                    edits.append(e)
                    stats[f"dia_backlink_{side.lower()}"] += 1
                else:
                    stats["dia_cell_not_found"] += 1
                    warnings.append(f"MANO-{side}-Zelle fehlt: Dia {vol} Scan {scan} par {no}")
            stats["dia_side_unknown"] += sum(1 for r in grows if not norm_side(r["side"]))

        if edits and not args.dry_run:
            path.write_text(apply_edits(text, edits), encoding="utf-8", newline="")
        print(f"  Dia vol{int(vol):02d}: {len(edits)} Edits", file=sys.stderr)

    # ---------------- Pass 2: Bildbaende — pb-Anker + corresp + URL-Fixes
    by_mano_vol = defaultdict(list)
    for r in rows:
        by_mano_vol[r["mano_vol"]].append(r)

    for vol in sorted(by_mano_vol, key=int):
        path = args.repo / "bildbaende" / "content" / f"magnum_vol{int(vol):02d}.xml"
        text = path.read_text(encoding="utf-8", newline="")
        pbs = list(PB_TAG_RE.finditer(text))
        n_count = Counter(m.group(1) for m in pbs)
        pb_by_n = {m.group(1): m for m in pbs}
        pb_order = [m.group(1) for m in pbs]
        edits = []

        pages = defaultdict(list)
        for r in by_mano_vol[vol]:
            pages[r["mano_pb"]].append(r)

        for pbn, prows in pages.items():
            if n_count.get(pbn, 0) != 1:
                stats["mano_pb_duplicate_skipped"] += len(prows)
                warnings.append(f"pb n=\"{pbn}\" mehrfach in Bd {vol} — uebersprungen")
                continue
            m = pb_by_n[pbn]
            anchors = []
            for r in prows:
                a = anchor_of_row.get(id(r))
                if a:
                    dia_file = f"UBW_III_160898_vol{int(r['dia_vol']):02d}.xml"
                    anchors.append(f"../../diaskeuebaende/content/{dia_file}#{a}")
            if "xml:id" not in m.group(0):
                mano_id = f"mano-v{int(vol):02d}-f{fol_from_pb(pbn)}"
                attrs = f' xml:id="{mano_id}"'
                if anchors:
                    attrs += f' corresp="{" ".join(dict.fromkeys(anchors))}"'
                edits.append((m.end() - 2, m.end() - 2, attrs.rstrip() + " "))
                stats["mano_anchor_set"] += 1

            # URL-Fix im zugehoerigen DIASKEUÈ-Link (nur gesicherte Objekte)
            page_end = text.find("<pb ", m.end())
            page_end = page_end if page_end > 0 else len(text)
            link_positions = [lm for lm in re.finditer(
                r"DIASKEU[^<]{0,4}-\s*Link", text[m.end():page_end])]
            for r in prows:
                if r["dia_vol"] not in url_base or not r["found_scan"]:
                    stats["mano_url_unfixable"] += 1
                    continue
                idx = 0
                sm = re.search(r"-(\d+)$", r["mano_id"])
                if sm and len(link_positions) > 1:
                    idx = int(sm.group(1)) - 1
                if idx >= len(link_positions):
                    stats["mano_url_cell_missing"] += 1
                    continue
                lpos = m.end() + link_positions[idx].end()
                tm = re.search(r'target="([^"]*)"', text[lpos:min(lpos + 700, page_end)])
                if not tm:
                    stats["mano_url_cell_missing"] += 1
                    continue
                new_url = f"https://dlc.mpg.de/image/{url_base[r['dia_vol']]}/{r['found_scan']}/"
                if tm.group(1) != new_url:
                    edits.append((lpos + tm.start(1), lpos + tm.end(1), new_url))
                    stats["mano_url_fixed"] += 1

        if edits and not args.dry_run:
            path.write_text(apply_edits(text, edits), encoding="utf-8", newline="")
        print(f"  MANO vol{int(vol):02d}: {len(edits)} Edits", file=sys.stderr)

    print("\n=== Ergebnis ===" + (" (DRY-RUN)" if args.dry_run else ""))
    for k, v in sorted(stats.items()):
        print(f"  {k}: {v}")
    if warnings:
        wpath = args.repo / "concordance" / "inject_warnings.txt"
        if not args.dry_run:
            wpath.write_text("\n".join(warnings) + "\n", encoding="utf-8")
        print(f"  Warnungen: {len(warnings)}" + ("" if args.dry_run else f" -> {wpath}"))


if __name__ == "__main__":
    main()
