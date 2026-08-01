# Strada — Magnum ac Novum Opus

TEI edition of Jacopo Strada's *Magnum ac Novum Opus* (the illustrated
"Bildbände", Forschungsbibliothek Gotha) and the accompanying descriptive
volumes *A.A.A. Numismatωn Antiquorum ΔΙΑΣΚΕΥΗ* (UB Würzburg), together with
the concordance that links a coin drawing to the passage describing it.

**Website: <https://grid-creators.github.io/strada-mano/>**

---

## Contents

| Path | What it holds |
|---|---|
| `bildbaende/` | TEI Boilerplate site for the Bildbände. XMLs in `content/`. |
| `diaskeuebaende/` | TEI Boilerplate site for the Diaskeué volumes. XMLs in `content/`. |
| `concordance/` | Generated concordance data plus the `dashboard.html` and `paare.html` views. |
| `scripts/` | The pipeline that builds the concordance — see `scripts/README.md`. |
| `manuals/` | Editorial instructions for transcription and encoding. |
| `xml-transcripts_GothaFormat/` | Earlier transcripts in the Gotha delivery format. |
| `DLC_Fixes/` | CSS fix for the DLC viewer, with a how-to screenshot. |

29 Bildbände are present (`magnum_vol01`–`vol14`, `vol16`–`vol30`; there is no
volume 15) and 8 Diaskeué volumes (`UBW_III_160898_vol01`–`vol08`).

## Viewing the TEI files

The XMLs carry an `<?xml-stylesheet?>` instruction and are rendered in the
browser by [TEI Boilerplate](https://dcl.ils.indiana.edu/teibp/) — no build
step. Serve the repository over HTTP and open a file:

```sh
python3 -m http.server 8777
# then open http://127.0.0.1:8777/bildbaende/content/magnum_vol01.xml
```

Opening the XML via `file://` does **not** work; the browser will not load the
stylesheet. Firefox renders these reliably. Chromium-based browsers are phasing
out their built-in XSLT 1.0 support, so the rendering may stop working there —
the concordance views are plain HTML and are unaffected.

Do not edit the other TEI Boilerplate files (`teibp.xsl`, `css/`, `js/`); they
are what makes the rendering work.

## Concordance

`concordance/` links each coin page in a Bildband to the paragraph describing it
in a Diaskeué volume. As of the data run of 6 July 2026, 8,212 reference rows
across 29 Bildbände yield 1,566 verified links; `dashboard.html` breaks the
status down per volume and `paare.html` shows drawing and description side by
side.

Rebuilding requires Python 3 and `lxml`, and the steps run in order:

```sh
cd scripts
python3 extract_concordance.py     # -> concordance/concordance.csv
python3 validate_concordance.py    # -> concordance/validation.csv
python3 inject_links.py --dry-run  # count first
python3 inject_links.py            # write xml:id anchors and backlinks
python3 build_paare.py             # -> concordance/paare_data.js
```

`suggest_links.py` produces editorial worklists for pages that still lack a
citation. Details and options are in `scripts/README.md`.

## Digitised originals

The scans are not in this repository; the volume lists on the website link
straight to the holding institutions.

**Bildbände** — Digital Libraries Connected (MPDL / Kunsthistorisches Institut
in Florenz), e.g. volume 1:
<https://dlc.mpdl.mpg.de/dlc/view/escidoc:102439/recto-verso>
Multivolume record:
<https://dlc.mpdl.mpg.de/dlc/viewMulti/escidoc:102426:11>
Digitisates are recorded for volumes 01–12, 29 and 30.

**Diaskeué** — PHAIDRA, University of Vienna, e.g. volume 1:
<https://phaidra.univie.ac.at/detail/o:528858> (CC BY-NC 2.0 AT).
Digitisates are recorded for volumes 01–04 and 06–08.
Multivolume record in the DLC:
<https://dlc.mpdl.mpg.de/dlc/viewMulti/escidoc:102454:3>

Note that PHAIDRA's older `/detail_object/o:…` URL form is dead — it returns an
error page while still answering HTTP 200. Use `/detail/o:…`.

## Branches

- `main` — the published site (this README, `index.html`) plus a snapshot of
  the edition. GitHub Pages builds from here.
- `Development` — the full editing history of the project.

The two branches do not share a common ancestor, so they cannot be merged into
one another directly.

## Sources and credits

- Bildbände: Forschungsbibliothek Gotha, Chart. A 2175. Scans: ThULB Jena.
- Diaskeué: UB Würzburg, III-160898. Scans: PHAIDRA, University of Vienna.
- Project sponsor: Projekt Digitization Lifecycle, Max-Planck-Institut für
  Bildungsforschung.

No licence has been declared for the contents of this repository. Reuse of the
digitised originals is governed by the terms of the holding institutions.
