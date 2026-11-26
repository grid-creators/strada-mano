#!/usr/bin/env python3
"""Typ-Referenzen der antiken Vorlagen (Feld SOURCE, REF.) in Normdaten-Links
umsetzen.

  RIC <Kaiser> <Nr.>  -> OCRE  https://numismatics.org/ocre/id/ric.<Bd>.<Kuerzel>.<Nr>
  RRC <Nr>.<Nr>[a]    -> CRRO  https://numismatics.org/crro/id/rrc-<Nr>.<Nr>[a]
  RPC <Bd> <Nr>       -> RPC Online  https://rpc.ashmus.ox.ac.uk/coins/<Bd>/<Nr>

Die RIC-Bandzuordnung folgt den Ausgaben, die OCRE fuer die Kaiser fuehrt:
RIC I (2. Aufl. 1984) fuer Augustus bis Vitellius, RIC II.1 (2. Aufl. 2007)
fuer die Flavier, RIC II (1926) fuer Nerva und Trajan, RIC II.3 (2. Aufl. 2019)
fuer Hadrian, RIC III fuer Antoninus Pius. Ob Volker Heenes fuer die Flavier
dieselbe Ausgabe zitiert, ist redaktionell zu bestaetigen; check_coin_refs.py
prueft die erzeugten IDs gegen OCRE.

Alle anderen Referenzen (Alfoeldi, Klawans, RPC ohne Band, Freitext) bleiben
als Text erhalten, ohne Link.
"""

import re

OCRE = "https://numismatics.org/ocre/id/"
CRRO = "https://numismatics.org/crro/id/"
RPC = "https://rpc.ashmus.ox.ac.uk/coins/"

# Kaiser (wie im Feld geschrieben, kleingeschrieben) -> (OCRE-Band, OCRE-Kuerzel, Anzeige-Band)
RIC_MAP = {
    "augustus": ("1(2)", "aug", "I²"),
    "tiberius": ("1(2)", "tib", "I²"),
    "caligula": ("1(2)", "gai", "I²"),
    "gaius": ("1(2)", "gai", "I²"),
    "claudius": ("1(2)", "cl", "I²"),
    "nero": ("1(2)", "ner", "I²"),
    "civil wars": ("1(2)", "cw", "I²"),
    "galba": ("1(2)", "gal", "I²"),
    "otho": ("1(2)", "ot", "I²"),
    "vitellius": ("1(2)", "vit", "I²"),
    "vespasian": ("2_1(2)", "ves", "II.1²"),
    "titus": ("2_1(2)", "tit", "II.1²"),
    "domitian": ("2_1(2)", "dom", "II.1²"),
    "nerva": ("2", "ner", "II"),
    "trajan": ("2", "tr", "II"),
    "hadrian": ("2_3(2)", "hdn", "II.3²"),
    "antoninus pius": ("3", "ant", "III"),
}
ALIASES = {"hadiran": "hadrian", "augustsus": "augustus", "civil warsn": "civil wars"}

EMP = r"Civil\s*Wars|Antoninus\s+Pius|[A-Z][a-z]+"
RIC_RE = re.compile(
    rf"(?:\bRIC\s+)?(?P<emp>{EMP})\s*(?P<n1>\d+)(?P<s1>[A-Za-z]?)"
    rf"(?:\s*[-–]\s*(?:RIC\s+(?:{EMP})\s+)?(?P<n2>\d+)(?P<s2>[A-Za-z]?))?")
RRC_RE = re.compile(r"\bRRC\s+(?P<a>\d+)\s*[./]\s*(?P<b>\d+)(?P<s>[a-z]?)(?:\s*-\s*[a-z])?")
RPC_RE = re.compile(r"\bRPC\s+(?P<vol>I{1,3}|IV|V|VI{0,3}|IX|X)\s+(?P<n>\d+)(?:\s*[-–]\s*(?P<n2>\d+))?")
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}
MAX_RANGE = 6   # Bereiche wie "RIC Augustus 316-318" werden bis zu dieser Laenge aufgefaechert


def _emp_key(s):
    k = re.sub(r"\s+", " ", s).strip().lower()
    return ALIASES.get(k, k)


def _ric(m):
    key = _emp_key(m.group("emp"))
    if key not in RIC_MAP:
        return []
    vol, abbr, shown = RIC_MAP[key]
    emp = " ".join(w.capitalize() for w in key.split())
    n1, s1 = int(m.group("n1")), m.group("s1") or ""
    nums = [f"{n1}{s1}"]
    if m.group("n2"):
        n2 = int(m.group("n2"))
        if n1 < n2 <= n1 + MAX_RANGE:
            nums = [str(n) for n in range(n1, n2 + 1)]
        else:
            nums.append(f"{n2}{m.group('s2') or ''}")
    out = []
    for n in nums:
        oid = f"ric.{vol}.{abbr}.{n}"
        out.append({"sys": "OCRE", "label": f"RIC {shown} {emp} {n}",
                    "id": oid, "url": OCRE + oid})
    return out


def parse_refs(raw):
    """'RIC Augustus 316 RRC 488.1' -> Liste von Referenzen
    {sys, label, id, url}; nicht verlinkbare Reste als {sys:'Text', label}."""
    s = re.sub(r"\s+", " ", raw or "").strip()
    if not s:
        return []
    out, spans = [], []
    for m in RRC_RE.finditer(s):
        rid = f"rrc-{m.group('a')}.{m.group('b')}{m.group('s')}"
        out.append({"sys": "CRRO", "label": f"RRC {m.group('a')}/{m.group('b')}{m.group('s')}",
                    "id": rid, "url": CRRO + rid})
        spans.append(m.span())
    for m in RPC_RE.finditer(s):
        vol = ROMAN[m.group("vol")]
        n1 = int(m.group("n"))
        n2 = int(m.group("n2")) if m.group("n2") else n1
        if not (n1 <= n2 <= n1 + MAX_RANGE):
            n2 = n1
        for n in range(n1, n2 + 1):
            out.append({"sys": "RPC", "label": f"RPC {m.group('vol')} {n}",
                        "id": f"rpc-{vol}-{n}", "url": f"{RPC}{vol}/{n}"})
        spans.append(m.span())
    for m in RIC_RE.finditer(s):
        if any(a <= m.start() < b for a, b in spans):
            continue
        refs = _ric(m)
        if refs:
            out.extend(refs)
            spans.append(m.span())
    # Reste (andere Corpora, Freitext) als Text behalten
    rest = s
    for a, b in sorted(spans, reverse=True):
        rest = rest[:a] + " " + rest[b:]
    rest = re.sub(r"\s+", " ", rest).strip(" ,;.")
    if re.search(r"[A-Za-z]{2,}", rest) and not re.fullmatch(r"(RIC|RRC|RPC)", rest):
        out.append({"sys": "Text", "label": rest})
    # Dubletten entfernen, Reihenfolge erhalten
    seen, uniq = set(), []
    for r in out:
        k = (r["sys"], r.get("id") or r["label"])
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    return uniq


if __name__ == "__main__":
    for t in ["RIC Augustus 316", "RIC Augustus 316-318", "RRC 488.1", "RRC 494/23",
              "RRC 480.2a-c RRC 480.3", "RPC I 1234", "RPC 1234", "RIC Hadiran 12",
              "RIC Civil Wars 5 RIC Civil Wars 7", "Tiberius 3-4", "Alföldi 123",
              "Klawans 23, p. 45, no. 3", "RIC Nero 99-100 (without legend SC) RIC Nero 101-102 (with legend SC)",
              "RIC Domitian 12 and 13 is also plausible.", "RIC Augustus 54A"]:
        print(f"{t!r:70} -> {[(r['sys'], r.get('id') or r['label']) for r in parse_refs(t)]}")
