# Konkordanz-Skripte (MANO ↔ Diaskeué)

Werkzeuge für die Verlinkung der Bildbände mit den Diaskeué-Textbänden,
siehe `../../Verlinkungsplan_MANO-Diaskeue.md` und
`../concordance/validation_report.md`.

Voraussetzungen: Python 3, `lxml` (nur für extract/validate/suggest/inject).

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

Bestätigt wird ein Verweis, wenn der Textvergleich (Ratio) ≥ 0,80 ergibt
oder ≥ 85 % des Bildband-Transkripts in Reihenfolge an der zitierten Stelle
wiederkehren (Spalte `coverage`, `resolved_by` endet dann auf `+coverage`).
Das zweite Kriterium fängt Transkripte, die mit „In una parte“ beginnen oder
mitten im Satz enden; echte Fehlverweise liegen unter 0,70.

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

## Gesamtlauf (Stand 26.11.2026)

    python3 extract_concordance.py
    python3 validate_concordance.py
    python3 suggest_links.py
    python3 check_coin_refs.py      # Netz: nomisma.org, RPC Online (Cache)
    python3 build_paare.py
    python3 build_dashboard.py

`inject_links.py` schreibt in die XML-Bestände und läuft nur, wenn neue
verifizierte Links eingespielt werden sollen.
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

## coin_refs.py

Setzt die Typ-Referenzen der antiken Vorlagen (Feld `SOURCE, REF.`) in
Normdaten-Links um: RIC → OCRE (`ric.1(2).aug.316`), RRC → CRRO
(`rrc-488.1`), RPC mit Bandangabe → RPC Online. Andere Corpora (Alföldi,
Klawans, Mlasowsky …) bleiben Text. Die RIC-Ausgaben je Kaiser stehen in
`RIC_MAP` (Flavier: RIC II.1², 2007).

    python3 coin_refs.py    # Selbsttest mit Beispielen

## check_coin_refs.py

Prüft die erzeugten Typ-IDs: OCRE/CRRO per Sammelabfrage am SPARQL-Endpunkt
von nomisma.org (holt auch Avers-/Revers-Legende), RPC per Abruf der
Typseite. Cache: `concordance/coin_refs_check.json`. Schreibt
`concordance/typ_restliste.csv` zur Durchsicht (`unbekannt`, `legende` =
Legende der Zeichnung weicht stark von der Normdaten-Legende ab,
`ohne_link`).

    python3 check_coin_refs.py             # nur neue IDs abfragen
    python3 check_coin_refs.py --offline   # nur Cache, Restliste neu

## build_dashboard.py

Erzeugt die eingebetteten Daten von `concordance/dashboard.html`
(`window.STRADA`) und den Datenstand neu aus `validation.csv`,
`review_list.csv` und `suggestions.csv`.

    python3 build_dashboard.py

## build_paare.py

Erzeugt `concordance/paare_data.js` für die Seite-an-Seite-Ansicht
`concordance/paare.html`: alle verifizierten Paare (Münzzeichnung ↔
Diaskeué-Beschreibung) mit IIIF-Bild-URLs aus dem neuen DLC (Goobi)
und ThULB-Fallback. Dazu je Paar die antike Vorlage (Census-Titel und
-Link aus `SOURCE, DESCRIPTION`/`SOURCE, ID`), die Typ-Links aus
`coin_refs.py` (Prüfstatus aus `coin_refs_check.json`), Kommentar und
Quellenkommentar sowie je Zeichnung die Felder der Kommentarmaske
(Beschreibung, Wasserzeichen, Vorzeichnung, Zeichenhilfen, Technik,
Zeichner, Bemerkungen, Census-Datensatz). Census-Links in der Zitierform
`https://database.census.de/detail/<CensusID>`; die alte Form
`census.bbaw.de/easydb/censusID=` führt seit dem Umzug der Datenbank auf
einen Fehler. Nach jedem Pipeline-Lauf neu ausführen.

    python3 build_paare.py

## concordance_lib.py

Gemeinsame Parser (Bildband-Tabellen, Zitier-Regex, Diaskeué-Seitenindex
mit Folio-/Paginierungs-Auflösung, Fuzzy-Normalisierung).
