#!/usr/bin/env python3
"""Prueft die aus SOURCE, REF. erzeugten Typ-Links (coin_refs.py) gegen die
Normdaten und schreibt die Restliste fuer die redaktionelle Durchsicht.

  OCRE/CRRO: Sammelabfragen am SPARQL-Endpunkt von nomisma.org (die
             Einzelseiten auf numismatics.org sind oft sehr langsam).
             Geholt werden Bezeichnung und Avers-/Revers-Legende.
  RPC:       Abruf der Typseite bei RPC Online (200 = vorhanden).

Ergebnisse werden in concordance/coin_refs_check.json zwischengespeichert;
ein erneuter Lauf fragt nur neue IDs ab (--refresh: alle).

Ausgabe:
  concordance/coin_refs_check.json   Cache: id -> {ok, label, obv, rev}
  concordance/typ_restliste.csv      Referenzen zur Durchsicht:
      unbekannt      ID existiert in OCRE/CRRO/RPC nicht
      legende        ID existiert, Legende der Zeichnung weicht stark ab
      ohne_link      Referenz ohne Normdaten-Link (anderes Corpus, Freitext,
                     RPC ohne Bandangabe)

Aufruf:  python3 check_coin_refs.py [--repo PFAD] [--refresh] [--offline]
"""

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

from coin_refs import parse_refs

SPARQL = "https://nomisma.org/query"
UA = "strada-mano-concordance/1.0 (coin type link check)"
CHUNK = 50      # laengere Abfragen scheitern an der URL-Laenge (HTTP 414)
LEGEND_T = 0.60   # darunter gilt die Legende als "stark abweichend"


def norm_legend(s):
    s = re.sub(r"\[[^\]]*\]", " ", s or "")          # [left rim vertical] u. ae.
    s = s.upper().replace("U", "V").replace("J", "I")
    return re.sub(r"[^A-Z]", "", s)


def _tokens(s):
    s = re.sub(r"\[[^\]]*\]", " ", s or "").upper().replace("U", "V").replace("J", "I")
    return re.findall(r"[A-Z]+", s)


def legend_score(drawn, *officials):
    """Beste Uebereinstimmung der gezeichneten Legende mit einer Normdaten-
    Legende. Verglichen wird mit Avers UND Revers (Strada ordnet die Seiten
    oft anders zu als die modernen Corpora) und mit jeder Variante
    ("CAESAR·IMP or CAESAR·IMP"). Gezaehlt wird das Beste aus
    Gesamtaehnlichkeit, Aehnlichkeit bei sortierten Woertern (andere
    Wortfolge) und Abdeckung (Strada zeichnet Legenden oft nur teilweise)."""
    a = norm_legend(drawn)
    cands = [c for o in officials if o for c in re.split(r"\s+or\s+", o)]
    if len(a) < 3 or not cands:
        return None
    ta = "".join(sorted(_tokens(drawn)))
    best = 0.0
    for c in cands:
        b = norm_legend(c)
        if not b:
            continue
        sm = SequenceMatcher(None, a, b, autojunk=False)
        cov = sum(x.size for x in sm.get_matching_blocks()) / len(a) if len(a) >= 6 else 0.0
        srt = SequenceMatcher(None, ta, "".join(sorted(_tokens(c))), autojunk=False).ratio()
        best = max(best, sm.ratio(), srt, cov)
    return best


def http_get(url, timeout=240, accept=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               **({"Accept": accept} if accept else {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def sparql_types(uris):
    q = """PREFIX nmo: <http://nomisma.org/ontology#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?t ?label ?ol ?rl WHERE {
  VALUES ?t { %s }
  ?t skos:prefLabel ?label . FILTER(lang(?label) = "en")
  OPTIONAL { ?t nmo:hasObverse ?o . ?o nmo:hasLegend ?ol }
  OPTIONAL { ?t nmo:hasReverse ?r . ?r nmo:hasLegend ?rl }
}""" % " ".join(f"<{u}>" for u in uris)
    url = SPARQL + "?" + urllib.parse.urlencode({"query": q})
    _, body = http_get(url, accept="application/sparql-results+json")
    out = {}
    for b in json.loads(body)["results"]["bindings"]:
        t = b["t"]["value"]
        e = out.setdefault(t, {"label": b["label"]["value"], "obv": "", "rev": ""})
        if "ol" in b and not e["obv"]:
            e["obv"] = b["ol"]["value"]
        if "rl" in b and not e["rev"]:
            e["rev"] = b["rl"]["value"]
    return out


def to_http(url):
    """nomisma fuehrt die Typ-URIs mit http://"""
    return url.replace("https://numismatics.org/", "http://numismatics.org/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--refresh", action="store_true", help="alle IDs neu abfragen")
    ap.add_argument("--offline", action="store_true", help="nur Cache verwenden")
    args = ap.parse_args()
    conc = args.repo / "concordance"
    cache_path = conc / "coin_refs_check.json"
    cache = {} if args.refresh or not cache_path.exists() else json.loads(cache_path.read_text())

    rows = list(csv.DictReader(open(conc / "validation.csv", encoding="utf-8")))
    refs_by_row = {r["mano_id"]: parse_refs(r["source_ref"]) for r in rows if r["source_ref"]}
    wanted = {}
    for refs in refs_by_row.values():
        for x in refs:
            if x["sys"] != "Text":
                wanted[x["id"]] = x

    todo = [i for i in wanted if i not in cache]
    if todo and not args.offline:
        nom = [i for i in todo if wanted[i]["sys"] in ("OCRE", "CRRO")]
        for k in range(0, len(nom), CHUNK):
            chunk = nom[k:k + CHUNK]
            for attempt in range(3):
                try:
                    found = sparql_types([to_http(wanted[i]["url"]) for i in chunk])
                    break
                except (urllib.error.URLError, TimeoutError, OSError) as e:
                    print(f"  SPARQL-Fehler ({e}), Versuch {attempt + 1}/3", file=sys.stderr)
                    time.sleep(20)
            else:
                print("  Abbruch: nomisma.org nicht erreichbar; Rest beim naechsten Lauf",
                      file=sys.stderr)
                break
            for i in chunk:
                hit = found.get(to_http(wanted[i]["url"]))
                cache[i] = ({"ok": True, **hit} if hit else {"ok": False})
                cache[i]["checked"] = date.today().isoformat()
            print(f"  OCRE/CRRO {min(k + CHUNK, len(nom))}/{len(nom)} geprueft", file=sys.stderr)
            cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True))
        for n, i in enumerate(x for x in todo if wanted[x]["sys"] == "RPC"):
            try:
                status, body = http_get(wanted[i]["url"], timeout=60)
                title = re.search(rb"<title>(.*?)</title>", body, re.S)
                cache[i] = {"ok": status == 200,
                            "label": title.group(1).decode("utf-8", "replace").strip() if title else ""}
            except urllib.error.HTTPError as e:
                cache[i] = {"ok": False} if e.code == 404 else None
            except (urllib.error.URLError, TimeoutError, OSError):
                cache[i] = None
            if cache[i] is None:
                del cache[i]
            else:
                cache[i]["checked"] = date.today().isoformat()
            time.sleep(0.5)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True))

    # Restliste
    out = []
    for r in rows:
        for x in refs_by_row.get(r["mano_id"], []):
            base = {"mano_id": r["mano_id"], "seite": r["side"], "source_ref": r["source_ref"],
                    "referenz": x["label"], "link": x.get("url", ""), "legende_zeichnung": r["legend"],
                    "legende_normdaten": "", "legenden_aehnlichkeit": ""}
            if x["sys"] == "Text":
                out.append(base | {"problem": "ohne_link"})
                continue
            c = cache.get(x["id"])
            if c is None:
                continue                      # noch nicht geprueft
            if not c["ok"]:
                out.append(base | {"problem": "unbekannt"})
                continue
            s = legend_score(r["legend"], c.get("obv"), c.get("rev"))
            if s is not None and s < LEGEND_T:
                official = " / ".join(x for x in (c.get("obv"), c.get("rev")) if x)
                out.append(base | {"problem": "legende", "legende_normdaten": official,
                                   "legenden_aehnlichkeit": f"{s:.2f}"})
    with open(conc / "typ_restliste.csv", "w", newline="", encoding="utf-8") as fh:
        cols = ["mano_id", "seite", "problem", "referenz", "link", "source_ref",
                "legende_zeichnung", "legende_normdaten", "legenden_aehnlichkeit"]
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(sorted(out, key=lambda d: (d["problem"], d["mano_id"])))

    from collections import Counter
    st = Counter((wanted[i]["sys"], "ok" if cache.get(i, {}).get("ok") else
                  ("fehlt" if i in cache else "ungeprueft")) for i in wanted)
    print("IDs:", dict(sorted(st.items())))
    print("Restliste:", dict(Counter(d["problem"] for d in out)), "->", conc / "typ_restliste.csv")


if __name__ == "__main__":
    main()
