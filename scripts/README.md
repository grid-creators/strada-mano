# Konkordanz-Skripte (MANO ↔ Diaskeué)

Werkzeuge für die Verlinkung der Bildbände mit den Diaskeué-Textbänden,
siehe `../../Verlinkungsplan_MANO-Diaskeue.md` und
`../concordance/validation_report.md`.

Voraussetzungen: Python 3, `lxml`.

## extract_concordance.py

Liest alle `bildbaende/content/magnum_vol*.xml`, extrahiert je Münzseite die
Metadaten-Tabellen (DIASKEUE-Zitat, DLC-Link, Transkript, Census-IDs, …) und
schreibt `concordance/concordance.csv`.

    python3 extract_concordance.py

## validate_concordance.py

Prüft die extrahierten Zitate gegen die Diaskeué-XMLs:
Folio/Seite auflösen → Absatznummer suchen → Transkript-Fuzzy-Abgleich →
DLC-URL-Kontrolle. Schreibt `concordance/validation.csv`.

    python3 validate_concordance.py            # alle Bände
    python3 validate_concordance.py --vols 4   # nur Bildband 4

Status-Werte in `check`: `verified`, `weak_match`, `text_mismatch`,
`no_found`, `no_near`, `no_not_found`, `target_page_missing`,
`dia_vol_missing` sowie die Extraktionsstatus (`template`, `empty`,
`partial`, `not_identified`).

## inject_links.py

Schreibt die **verifizierten** Links (Status `verified` in `validation.csv`)
in beide XML-Bestände: `xml:id`-Anker + `@corresp` auf den Bildband-`<pb>`,
`xml:id` auf den Diaskeué-Metadatenblöcken, Backlinks in den
`MANO ID – OBVERSE/REVERSE`-Zellen (mit `cRef` und ThULB-Bild-URL) sowie
Regeneration fehlerhafter DLC-URLs. Stringbasiert (minimale Diffs),
idempotent, zeilenenden-erhaltend.

    python3 inject_links.py --dry-run   # nur zählen
    python3 inject_links.py             # schreiben

Reihenfolge beachten: erst `extract_concordance.py`, dann
`validate_concordance.py`, dann `inject_links.py`.
Warnungen landen in `concordance/inject_warnings.txt`.

## suggest_links.py

Erzeugt redaktionelle Arbeitslisten: `concordance/suggestions.csv`
(Kandidaten für Bildband-Seiten ohne Diaskeué-Zitat, über Legenden-Abgleich
und Positionsfenster zwischen verifizierten Nachbarseiten) und
`concordance/review_list.csv` (von der Validierung beanstandete Verweise
samt bestem Textfund, erkennt u. a. falsche Bandnummern).

    python3 suggest_links.py

## convert_gotha.py

Konvertiert ein Diaskeué-Transkript aus `xml-transcripts_GothaFormat/`
(Gotha/Erfurt-Format: `<br number>`, `<nfol>`, `<pagina>`, `<c>`, `<sec>`,
`<f>`, `<ofol>`, `<uc>`) in das content-Format inkl. generierter
Absatz-Metadatenblöcke (TN-IDENTIFIER vorbefüllt). Verweigert das
Überschreiben einer existierenden Zieldatei.

    python3 convert_gotha.py --vol 5

## build_paare.py

Erzeugt `concordance/paare_data.js` für die Seite-an-Seite-Ansicht
`concordance/paare.html`: alle verifizierten Paare (Münzzeichnung ↔
Diaskeué-Beschreibung) mit IIIF-Bild-URLs aus dem neuen DLC (Goobi)
und ThULB-Fallback. Nach jedem Pipeline-Lauf neu ausführen.

    python3 build_paare.py

## concordance_lib.py

Gemeinsame Parser (Bildband-Tabellen, Zitier-Regex, Diaskeué-Seitenindex
mit Folio-/Paginierungs-Auflösung, Fuzzy-Normalisierung).
