#!/usr/bin/env python3
"""Phase 3: Konvertiert ein Diaskeué-Transkript im "Gotha/Erfurt"-Format
(xml-transcripts_GothaFormat/) in das Zielformat der content-Baende.

Format-Mapping (empirisch abgeleitet aus dem Bandpaar vol04
Gotha-Rohfassung <-> diaskeuebaende/content/UBW_III_160898_vol04.xml):

  <br number="005r"/>          -> </p></div><pb n="fol. F | P. P | Scan N"/><div><p>
  <nfol fol="4"/>              -> Folio-Teil des naechsten pb (nur Rectos)
  <pagina pag="1128."/>        -> P.-Teil des pb (gedruckte Seite)
  <c>/<sec>                    -> <div><head><label rendition="#x-lar"><seg rendition="#i">
  <pre>                        -> <seg rendition="#i">
  <f>/<ofol> (Kustode/Signatur)-> <seg rendition="#khiFootnote">
  <uc>                         -> <unclear reason="illegible">
  <table>/<tr>/<td>            -> <table>/<row rendition="#khiVtop">/<cell>
  nummerierter Absatz "N. ..." -> Metadaten-<note> (TN-IDENTIFIER vorbefuellt,
                                  PHAIDRA/CENSUS/MANO leer) + Text

Der TEI-Header wird aus dem Nachbarband vol04 uebernommen.

Aufruf:  python3 convert_gotha.py [--vol 5] [--repo PFAD]
"""

import argparse
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from lxml import etree

GOTHA_FILES = {
    5: "UBW_III_160898_vol05-korr_dlf_fin-000_wz03.xml",
}

NOTE_TMPL = """
        <!-- ////////////////////////////////// META DATA BLOCK ////////////////////////////////////////// -->
        <lb/>
        <note type='editorial'>
            <lb/>
            <hi>Metadata for upcoming paragraph {no}</hi>
            <lb/>
                            <!-- .......................................IDENTIFIERS............................................ -->

                            <label rendition="#b">IDENTIFIERS</label>

                            <table>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">TN-IDENTIFIER:</cell>
                                    <cell>UBW, III-160898, vol. {vol}, fol. {fol}, p. {pag}, par. {no}</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">PHAIDRA-ID:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">CENSUS–ID:</cell>
                                    <cell>
                                        <ref target="http://census.bbaw.de/easydb/censusID="></ref>
                                    </cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">NAME/PLACE IN ORDER:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                            </table>

                            <!-- .......................................EDITORIAL COMMENT...................................... -->

                            <label rendition="#b">EDITORIAL COMMENT</label>

                            <table>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">MANO ID – OBVERSE:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">MANO ID – REVERSE:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">COLLECTION:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">SOURCE-TYPE:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">SOURCE, DESCRIPTION:</cell>
                                    <cell>xxxxx</cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">SOURCE, ID:</cell>
                                    <cell>
                                    <ref target="http://census.bbaw.de/easydb/censusID=">
                                        ·  (Census ID: )
                                    </ref><lb/></cell>
                                </row>
                                <row rendition="#khiTable">
                                    <cell rendition="#r">COMMENT:</cell>
                                    <cell>
                                        xxxxx
                                    </cell>
                                </row>
                            </table>
        </note>
        <!-- / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / / -->
        <lb/>"""

PARA_START_RE = re.compile(r"^\s*(\d+)\.(?=\s)")


class Converter:
    def __init__(self, vol, root):
        self.vol = vol
        self.root = root
        self.out = []
        self.in_p = False
        self.scan = 0
        self.pages = self._collect_pages()
        self.cur_fol = ""
        self.cur_pag = ""
        self._last_recto = None

    def _collect_pages(self):
        """br-Index -> (fol, pag): nfol/pagina folgen ihrem br in Dokumentordnung."""
        pages = []
        for el in self.root.iter():
            if el.tag == "br":
                pages.append({"fol": "", "pag": ""})
            elif el.tag == "nfol" and pages:
                pages[-1]["fol"] = el.get("fol", "")
            elif el.tag == "pagina" and pages:
                pages[-1]["pag"] = el.get("pag", "")
        return pages

    # ---------------- Ausgabe-Helfer

    def emit(self, s):
        self.out.append(s)

    def open_p(self):
        if not self.in_p:
            self.emit("<p>")
            self.in_p = True

    def close_p(self):
        if self.in_p:
            self.emit("</p>\n")
            self.in_p = False

    def page_break(self):
        self.scan += 1
        rec = self.pages[self.scan - 1]
        fol, pag = rec["fol"], rec["pag"]
        if fol:
            self.cur_fol = fol
            self._last_recto = fol
        elif self._last_recto:
            self.cur_fol = self._last_recto + "v"
            self._last_recto = None
        else:
            self.cur_fol = ""
        self.cur_pag = pag
        was_in_p = self.in_p
        self.close_p()
        self.emit(f'</div><pb n="fol. {fol} | P. {pag} | Scan {self.scan}"/><div>\n ')
        self.open_p()
        if not was_in_p:
            self.emit("\n<lb/>")

    def head(self, el):
        self.close_p()
        self.emit('</div>\n<div>\n        <head><label rendition="#x-lar">'
                  '<seg rendition="#i"><lb/>')
        self.inline_children(el)
        self.emit('<lb/></seg></label></head>')
        self.open_p()
        self.emit("<lb/>\n")

    def note_for(self, no):
        pag = self.cur_pag if self.cur_pag else ""
        fol = self.cur_fol if self.cur_fol else ""
        self.emit(NOTE_TMPL.format(vol=self.vol, fol=fol, pag=pag, no=no))

    # ---------------- Rekursive Inline-Verarbeitung

    def inline_children(self, el, skip_tags=()):
        if el.text:
            self.emit(escape(el.text))
        for ch in el:
            if isinstance(ch, etree._Comment):
                if ch.tail:
                    self.emit(escape(ch.tail))
                continue
            self.inline(ch)
            if ch.tail:
                self.emit(escape(ch.tail))

    def inline(self, el):
        t = el.tag
        if t == "lb":
            self.emit("<lb/>\n")
        elif t == "br":
            self.page_break()
        elif t in ("nfol", "pagina"):
            pass  # bereits im pb verarbeitet
        elif t == "pre":
            self.emit('<seg rendition="#i"><lb/>')
            self.inline_children(el)
            self.emit("</seg>")
        elif t in ("f", "ofol"):
            self.emit('<seg rendition="#khiFootnote"><lb/>')
            self.inline_children(el)
            self.emit("<lb/></seg>")
        elif t == "uc":
            self.emit('<unclear reason="illegible">')
            self.inline_children(el)
            self.emit("</unclear>")
        else:  # unbekannt: nur Inhalt
            self.inline_children(el)

    # ---------------- Blockebene

    def paragraph(self, el):
        # nummerierter Absatz? (Nummer am Zeilenanfang nach optionalem Intro)
        text = "\n".join(s for s in el.itertext())
        stripped = re.sub(r"^\s*In (una|altera)[^\n]*\n?", "", text)
        m = PARA_START_RE.match(stripped)
        self.open_p()
        if m:
            self.note_for(int(m.group(1)))
        self.inline_children(el)

    def table(self, el):
        self.close_p()
        self.emit("<table>\n")
        for tr in el.iter("tr"):
            self.emit('<row rendition="#khiVtop">\n')
            for td in tr.iter("td"):
                self.emit("<cell>")
                self.inline_children(td)
                self.emit("</cell>\n")
            self.emit("</row>\n")
        self.emit("</table>\n")
        self.open_p()

    def run(self):
        self.emit("<body><div>")
        self.open_p()
        if self.root.text:
            self.emit(escape(self.root.text))
        for el in self.root:
            if isinstance(el, etree._Comment):
                if el.tail:
                    self.emit(escape(el.tail))
                continue
            t = el.tag
            if t in ("c", "sec"):
                self.head(el)
            elif t == "p":
                self.paragraph(el)
            elif t == "table":
                self.table(el)
            elif t == "br":
                self.page_break()
            elif t in ("nfol", "pagina"):
                pass
            elif t == "lb":
                self.emit("<lb/>\n")
            elif t == "pre":
                self.open_p()
                self.inline(el)
            else:
                self.inline(el)
            if el.tail:
                self.open_p() if t not in ("nfol", "pagina", "lb") else None
                self.emit(escape(el.tail))
        self.close_p()
        self.emit("</div>\n        </body>")
        return "".join(self.out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vol", type=int, default=5)
    ap.add_argument("--repo", default=Path(__file__).resolve().parent.parent, type=Path)
    args = ap.parse_args()

    src = args.repo / "xml-transcripts_GothaFormat" / GOTHA_FILES[args.vol]
    tmpl = args.repo / "diaskeuebaende" / "content" / "UBW_III_160898_vol04.xml"
    dst = args.repo / "diaskeuebaende" / "content" / f"UBW_III_160898_vol{args.vol:02d}.xml"
    if dst.exists():
        sys.exit(f"Zieldatei existiert bereits: {dst} — bitte erst entfernen.")

    root = etree.parse(str(src)).getroot()
    body = Converter(args.vol, root).run()

    # TEI-Header vom Nachbarband uebernehmen (bis vor <body>)
    tmpl_text = tmpl.read_text(encoding="utf-8")
    header = tmpl_text[:tmpl_text.index("<body>")]
    dst.write_text(header + body + "\n  </text>\n</TEI>\n", encoding="utf-8")

    n_pages = body.count("<pb ")
    n_notes = body.count("Metadata for upcoming paragraph")
    print(f"{dst.name}: {n_pages} Seiten, {n_notes} Absatz-Metadatenbloecke")


if __name__ == "__main__":
    main()
