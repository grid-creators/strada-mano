"""Gemeinsame Funktionen für Extraktion und Validierung der
MANO-(Bildband-) <-> Diaskeué-Konkordanz.

Bildband-Seite:  pro <pb> ein redaktioneller Block mit Tabellenzeilen
                 (Label-Zelle rendition="#r", Wert-Zelle daneben).
Diaskeué-Seite:  <pb n="fol. 173v | P. 173. | Scan 343"/>, Beschreibungs-
                 absätze beginnen im Fließtext mit "N." am Zeilenanfang.
"""

import re
import unicodedata
from pathlib import Path

from lxml import etree

TEI_NS = "http://www.tei-c.org/ns/1.0"


def _local(tag):
    return etree.QName(tag).localname if isinstance(tag, str) and tag.startswith("{") else tag


def norm_label(s):
    """Tabellen-Label auf Vergleichsform bringen: 'DIASKEUÈ-Link: ' -> 'DIASKEUELINK'."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def text_of(el, exclude_editorial=False):
    """Textinhalt eines Elements; <lb/> wird zu Zeilenumbruch."""
    parts = []

    def walk(e):
        if isinstance(e, etree._Comment):
            if e.tail:
                parts.append(e.tail)
            return
        loc = etree.QName(e).localname
        if exclude_editorial and loc == "note" and e.get("type") == "editorial":
            if e.tail:
                parts.append(e.tail)
            return
        if loc == "lb":
            parts.append("\n")
        if e.text:
            parts.append(e.text)
        for child in e:
            walk(child)
        if e.tail:
            parts.append(e.tail)

    if el.text:
        parts.append(el.text)
    for child in el:
        walk(child)
    return "".join(parts)


def squash(s):
    return re.sub(r"\s+", " ", s or "").strip()


# ---------------------------------------------------------------- Bildbände

CITATION_RE = re.compile(
    r"UBW[,.]?\s*III[-–—]?\s*160898[,.]?\s*Vol\.?\s*(?P<vol>\d+)",
    re.IGNORECASE,
)
FOL_RE = re.compile(
    r"fol\.?\s*(?P<f1>\d+)\s*(?P<s1>[rv])?(?:\s*[-–]\s*(?P<f2>\d+)\s*(?P<s2>[rv])?)?",
    re.IGNORECASE,
)
NO_RE = re.compile(r"(?:no|nr|par)\.?\s*(?P<no>\d+)\s*\.?\s*$", re.IGNORECASE)
PAG_RE = re.compile(r"(?:pag|pap|p)\.?\s*(?P<p1>\d+)(?:\s*[-–]\s*(?P<p2>\d+))?", re.IGNORECASE)


def parse_citation(raw):
    """Zitat wie 'UBW, III-160898, Vol. 02, fol. 173v, pag. 173, no. 01.'
    -> dict oder None. Toleriert Tippfehler (pap.), doppeltes pag., Bereiche."""
    s = squash(raw)
    if not s:
        return None
    if "???" in s:
        return {"status": "template", "raw": s}
    if re.fullmatch(r"no[a-z]*\s+iden[a-z]*[.!?]?", s, re.IGNORECASE):
        return {"status": "not_identified", "raw": s}
    if re.fullmatch(r"[.\-–?]+", s):
        return {"status": "empty", "raw": s}
    m = CITATION_RE.search(s)
    if not m:
        return {"status": "parse_error", "raw": s}
    vol = int(m.group("vol"))
    rest = s[m.end():]

    fm = FOL_RE.search(rest)
    if not fm:
        # Band eingetragen, Folio nie ergaenzt: "UBW, III-160898, Vol. 04, fol."
        return {"status": "partial", "vol": vol, "raw": s}
    fols = []
    if fm:
        f1 = fm.group("f1") + (fm.group("s1") or "r").lower()
        fols.append(f1)
        if fm.group("f2"):
            fols.append(fm.group("f2") + (fm.group("s2") or "v").lower())

    no = None
    nm = NO_RE.search(rest)
    pags = PAG_RE.findall(rest[fm.end():] if fm else rest)
    if nm:
        no = int(nm.group("no"))
        # pag-Angabe(n) vor dem no.
        pag = pags[0][0] if pags else None
    elif len(pags) >= 2:
        # Sonderform "pag. 466, pag. 22": zweites pag ist die Nummer
        pag, no = pags[0][0], int(pags[-1][0])
    elif len(pags) == 1:
        pag = pags[0][0]
    else:
        pag = None

    if not fols:
        return {"status": "parse_error", "raw": s}
    return {"status": "ok", "vol": vol, "fols": fols, "pag": pag, "no": no, "raw": s}


def extract_bildband(path):
    """Liefert Liste von Seiten-Records eines Bildbands.

    Ein Record pro <pb>; Tabellenzeilen (label -> Werte) werden in
    Dokumentreihenfolge eingesammelt. Mehrfach vorkommende Labels
    (z. B. zwei Münzzeichnungen auf einer Seite) werden Listen.
    """
    tree = etree.parse(str(path), etree.XMLParser(recover=True, huge_tree=True))
    body = tree.find(f".//{{{TEI_NS}}}body")
    pages = []
    cur = None
    for el in body.iter():
        if isinstance(el, etree._Comment):
            continue
        loc = etree.QName(el).localname
        if loc == "pb":
            cur = {"pb": squash(el.get("n", "")), "fields": {}, "refs": {}, "refpairs": {}}
            pages.append(cur)
        elif loc == "row" and cur is not None:
            cells = [c for c in el if not isinstance(c, etree._Comment)
                     and etree.QName(c).localname == "cell"]
            if len(cells) < 2:
                continue
            label = norm_label(squash(text_of(cells[0])))
            if not label:
                continue
            value = squash(text_of(cells[1]))
            refs = [r for r in cells[1].iter(f"{{{TEI_NS}}}ref") if r.get("target")]
            targets = [r.get("target") for r in refs]
            cur["fields"].setdefault(label, []).append(value)
            if targets:
                cur["refs"].setdefault(label, []).extend(targets)
                cur["refpairs"].setdefault(label, []).extend(
                    (r.get("target"), squash(text_of(r))) for r in refs)
    return pages


def is_template(value):
    """Unausgefuellte Auswahlvorlage der Kommentarmaske, z. B.
    'None | Ruler | Compasses | Other:' oder 'Obverse | Reverse | Not determined'."""
    return value.count(" | ") >= 2


# --------------------------------------------------------------- Diaskeué

DIA_PB_RE = re.compile(
    r"fol\.?\s*(?:(?P<f>\d+)\s*\.?\s*(?P<side>[rv])?)?\s*\|\s*P\.?\s*(?P<pag>\d+)?\.?\s*\|\s*Scan\s*(?P<scan>\d+)",
    re.IGNORECASE,
)
PARA_NO_RE = re.compile(r"^\s*(\d+)\.(?=\s|$)", re.MULTILINE)


class DiaVolume:
    """Index eines Diaskeué-Bands. Primaerschluessel ist die Scan-Nummer
    (immer vorhanden); Folio (nur Band 2 foliiert) und gedruckte Seite (P.)
    sind Zugriffswege darauf."""

    def __init__(self, path):
        self.path = Path(path)
        self.keys = []            # Scan-Nummern in Dokumentreihenfolge
        self.info = {}            # scan -> {"fol": ..., "pag": ...}
        self.text = {}            # scan -> Text (ohne editorial notes)
        self.para_nos = {}        # scan -> {Absatznummer: Offset im Text}
        self.by_fol = {}          # "173v" -> scan
        self.by_pag = {}          # "173"  -> scan
        self._parse()

    def _parse(self):
        tree = etree.parse(str(self.path), etree.XMLParser(recover=True, huge_tree=True))
        body = tree.find(f".//{{{TEI_NS}}}body")
        # Body in pb-Segmente schneiden: wir laufen ueber die Wurzelserialisierung
        # und nutzen text_of mit exclude_editorial auf Segmentbasis.
        # Einfacher Weg: Dokumentordnung, Text an aktuelles Folio anhaengen.
        cur_key = None
        buf = {}

        def add(txt):
            if cur_key is not None and txt:
                buf.setdefault(cur_key, []).append(txt)

        skip_root = None
        for ev, el in etree.iterwalk(body, events=("start", "end")):
            if isinstance(el, etree._Comment):
                continue
            loc = etree.QName(el).localname
            if ev == "start":
                if skip_root is not None:
                    continue
                if loc == "note" and el.get("type") == "editorial":
                    skip_root = el
                    continue
                if loc == "pb":
                    n = el.get("n", "")
                    m = DIA_PB_RE.search(n)
                    if m:
                        cur_key = int(m.group("scan"))
                        pag = m.group("pag") or ""
                        # Foliierungskonventionen: Band 2 foliiert beide
                        # Seiten ("173v"); die uebrigen Baende nur Rectos
                        # ohne Suffix ("fol. 3") -> Verso aus Folge ableiten.
                        if m.group("f"):
                            side = (m.group("side") or "r").lower()
                            fol = m.group("f") + side
                            self._last_recto = m.group("f") if side == "r" else None
                        elif getattr(self, "_last_recto", None):
                            fol = self._last_recto + "v"
                            self._last_recto = None
                        else:
                            fol = ""
                        self.keys.append(cur_key)
                        self.info[cur_key] = {"fol": fol, "pag": pag}
                        if fol:
                            self.by_fol.setdefault(fol, cur_key)
                        if pag:
                            self.by_pag.setdefault(pag, cur_key)
                    else:
                        cur_key = None
                elif loc == "lb":
                    add("\n")
                if el.text and skip_root is None:
                    add(el.text)
            else:  # end
                if el is skip_root:
                    skip_root = None
                    if el.tail:
                        add(el.tail)
                    continue
                if skip_root is None and el.tail:
                    add(el.tail)

        for key, parts in buf.items():
            t = "".join(parts)
            self.text[key] = t
            self.para_nos[key] = {int(m.group(1)): m.start()
                                  for m in PARA_NO_RE.finditer(t)}

    def resolve(self, fols, pag):
        """Zitierte Folios bzw. gedruckte Seite -> Scan-Schluessel (Liste).
        Folio-Weg zuerst (nur Band 2 foliiert), sonst Seiten-Weg."""
        keys = [self.by_fol[f] for f in fols if f in self.by_fol]
        how = "fol"
        if not keys and pag:
            p1 = pag.split("-")[0].strip()
            if p1 in self.by_pag:
                keys = [self.by_pag[p1]]
                p2 = pag.split("-")[-1].strip()
                if p2 != p1 and p2 in self.by_pag:
                    keys.append(self.by_pag[p2])
            how = "pag"
        return keys, (how if keys else "")

    def around(self, key, before=1, after=2):
        """Scan-Schluessel der Nachbarseiten (Blattwechsel-Toleranz)."""
        try:
            i = self.keys.index(key)
        except ValueError:
            return []
        return self.keys[max(0, i - before):i + after + 1]

    def stream_from(self, key, offset):
        """Fortlaufender Text ab (Scan, Offset) ueber Seitengrenzen hinweg."""
        try:
            i = self.keys.index(key)
        except ValueError:
            return ""
        chunks = [self.text.get(key, "")[offset:]]
        for k in self.keys[i + 1:i + 4]:
            chunks.append(self.text.get(k, ""))
        return "\n".join(chunks)


def norm_for_match(s):
    """Fuer Fuzzy-Vergleich: Kleinbuchstaben, u=v, nur Alphanumerisches."""
    s = squash(s).lower().replace("v", "u")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
