#!/usr/bin/env python3
"""Phase 3: Vorschlags-Tooling fuer fehlende und problematische Verweise.

Erzeugt zwei redaktionelle Arbeitslisten:

concordance/suggestions.csv
    Fuer Bildband-Seiten OHNE Diaskeué-Zitat (Status empty/partial), aber mit
    ausgefuellter Muenz-Legende: Kandidaten-Absaetze aus den Diaskeué-Baenden.
    Signale: (a) Legende gegen die im Absatztext zitierten Inschriften,
    (b) Positionsfenster zwischen den naechsten verifizierten Nachbarseiten
    (die Bildbaende folgen der Ordnung der Diaskeué).

concordance/review_list.csv
    Die von der Validierung beanstandeten Verweise (weak_match,
    text_mismatch, no_not_found, no_found, target_page_missing) samt
    bestem Textfund ueber alle Baende (erkennt z. B. falsche Bandnummern).

Aufruf:  python3 suggest_links.py [--repo PFAD]
"""

import argparse
import csv
import re
import sys
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

from concordance_lib import DiaVolume, norm_for_match

INSCR_RE = re.compile(r"[A-ZΑ-Ω][A-ZΑ-ΩO0-9.\s·]{3,}")
SUGGEST_MIN = 0.60
DIA_VOLS = (1, 2, 3, 4, 5, 6, 7, 8)


def norm_inscr(s):
    """Inschrift/Legende vergleichbar machen: nur Grossbuchstaben/Ziffern."""
    s = s.upper().replace("U", "V")
    return re.sub(r"[^A-Z0-9Α-Ω]", "", s)


class ParaIndex:
    """Alle nummerierten Absaetze aller verfuegbaren Diaskeué-Baende."""

    def __init__(self, repo):
        self.entries = []
        self.by_vol = defaultdict(list)
        for v in DIA_VOLS:
            path = repo / "diaskeuebaende" / "content" / f"UBW_III_160898_vol{v:02d}.xml"
            if not path.exists():
                continue
            dia = DiaVolume(path)
            for scan in dia.keys:
                for no, off in dia.para_nos.get(scan, {}).items():
                    text = dia.stream_from(scan, off)[:800]
                    inscr = [norm_inscr(m.group(0)) for m in INSCR_RE.finditer(text)]
                    inscr = [i for i in inscr if len(i) >= 4]
                    e = {"vol": v, "scan": scan, "no": no,
                         "fol": dia.info[scan]["fol"], "pag": dia.info[scan]["pag"],
                         "text": text, "norm": norm_for_match(text)[:400],
                         "inscr": inscr, "inscr_all": "|".join(inscr)}
                    self.entries.append(e)
                    self.by_vol[str(v)].append(e)
            print(f"  indexiert: vol{v:02d} ({sum(len(dia.para_nos[k]) for k in dia.keys)} Absaetze)",
                  file=sys.stderr)

    def in_window(self, vol, lo, hi):
        return [e for e in self.by_vol.get(str(vol), [])
                if lo <= e["scan"] <= hi]


def legend_score(norm_leg, entry):
    if not norm_leg or len(norm_leg) < 4:
        return 0.0
    if norm_leg in entry["inscr_all"]:
        return 1.0
    best = 0.0
    for i in entry["inscr"]:
        if abs(len(i) - len(norm_leg)) > max(6, len(norm_leg)):
            continue
        r = SequenceMatcher(None, norm_leg, i).ratio()
        best = max(best, r)
    return best


def fmt_cand(e, score):
    fol = e["fol"] or "?"
    pag = e["pag"] or "?"
    return (f"vol {e['vol']}, fol. {fol}, pag. {pag}, no. {e['no']} "
            f"(Scan {e['scan']}) [{score:.2f}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.repo / "concordance" / "validation.csv",
                                    encoding="utf-8")))
    idx = ParaIndex(args.repo)

    # ---------- Positionsfenster aus verifizierten Nachbarn -------------
    by_vol_rows = defaultdict(list)
    for r in rows:
        by_vol_rows[r["mano_vol"]].append(r)

    def window_for(vrows, i):
        """(dia_vol, scan_lo, scan_hi) aus naechsten verifizierten Nachbarn."""
        prev = next_ = None
        for j in range(i - 1, -1, -1):
            if vrows[j]["check"] == "verified":
                prev = vrows[j]
                break
        for j in range(i + 1, len(vrows)):
            if vrows[j]["check"] == "verified":
                next_ = vrows[j]
                break
        if prev and next_ and prev["dia_vol"] == next_["dia_vol"]:
            a, b = int(prev["found_scan"]), int(next_["found_scan"])
            return prev["dia_vol"], min(a, b) - 1, max(a, b) + 1
        anchor = prev or next_
        if anchor:
            s = int(anchor["found_scan"])
            return anchor["dia_vol"], s - 15, s + 15
        return None

    # ---------- 1. Vorschlaege fuer empty/partial ------------------------
    sugg_rows = []
    n_conf = 0
    for vol, vrows in sorted(by_vol_rows.items(), key=lambda x: int(x[0])):
        for i, r in enumerate(vrows):
            if r["cit_status"] not in ("empty", "partial"):
                continue
            norm_leg = norm_inscr(r["legend"])
            if len(norm_leg) < 4:
                continue
            win = window_for(vrows, i)
            if r["cit_status"] == "partial" and r["dia_vol"]:
                # Band ist zitiert: Fenster ggf. auf diesen Band einschraenken
                if not win or win[0] != r["dia_vol"]:
                    win = None
                cand_pool = (idx.in_window(*win) if win
                             else idx.by_vol.get(r["dia_vol"], []))
            else:
                cand_pool = idx.in_window(*win) if win else []

            scored = sorted(((legend_score(norm_leg, e), e) for e in cand_pool),
                            key=lambda x: -x[0])
            top = [(s, e) for s, e in scored[:3] if s >= SUGGEST_MIN]
            if not top and not win:
                # kein Fenster: bandweite Suche nur ueber exakte Inschrift
                hits = [e for e in idx.entries if norm_leg in e["inscr_all"]]
                top = [(1.0, e) for e in hits[:3]]
            if not top:
                continue
            if top[0][0] == 1.0:
                n_conf += 1
            sugg_rows.append({
                "mano_id": r["mano_id"], "mano_vol": vol, "mano_pb": r["mano_pb"],
                "side": r["side"], "status": r["cit_status"],
                "name_in_order": r["name_in_order"], "legend": r["legend"],
                "window": (f"vol {win[0]}, Scan {win[1]}-{win[2]}" if win else ""),
                "vorschlag_1": fmt_cand(top[0][1], top[0][0]),
                "vorschlag_2": fmt_cand(top[1][1], top[1][0]) if len(top) > 1 else "",
                "vorschlag_3": fmt_cand(top[2][1], top[2][0]) if len(top) > 2 else "",
                "text_vorschlag_1": re.sub(r"\s+", " ", top[0][1]["text"])[:180],
            })

    out1 = args.repo / "concordance" / "suggestions.csv"
    with open(out1, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sugg_rows[0].keys()))
        w.writeheader()
        w.writerows(sugg_rows)

    # ---------- 2. Review-Liste fuer beanstandete Verweise ---------------
    review = []
    problems = [r for r in rows if r["check"] in
                ("weak_match", "text_mismatch", "no_not_found", "no_found",
                 "target_page_missing", "dia_vol_missing")]
    for r in problems:
        best_s, best_e = 0.0, None
        q = norm_for_match(r["transcript"])[:240]
        if len(q) >= 60:
            for e in idx.entries:
                sm = SequenceMatcher(None, q, e["norm"][:len(q) + 60])
                if sm.quick_ratio() < 0.6:
                    continue
                s = sm.ratio()
                if s > best_s:
                    best_s, best_e = s, e
        hint = ""
        if best_e and best_s >= 0.75:
            hint = "Textfund"
            if str(best_e["vol"]) != r["dia_vol"]:
                hint = f"FALSCHER BAND? Zitat sagt vol {r['dia_vol']}, Text steht in vol {best_e['vol']}"
        review.append({
            "mano_id": r["mano_id"], "check": r["check"],
            "match_ratio": r["match_ratio"], "cit_raw": r["cit_raw"],
            "gefunden_bei": r["found_fol"],
            "bester_textfund": fmt_cand(best_e, best_s) if best_e else "",
            "hinweis": hint,
        })

    out2 = args.repo / "concordance" / "review_list.csv"
    with open(out2, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(review[0].keys()))
        w.writeheader()
        w.writerows(review)

    print(f"\nVorschlaege: {len(sugg_rows)} Seiten mit Kandidaten -> {out1}")
    print(f"  davon mit exaktem Legenden-Treffer: {n_conf}")
    print(f"Review-Liste: {len(review)} Faelle -> {out2}")
    hints = sum(1 for r in review if r["hinweis"].startswith("FALSCHER"))
    print(f"  davon mutmasslich falsche Bandnummer: {hints}")


if __name__ == "__main__":
    main()
