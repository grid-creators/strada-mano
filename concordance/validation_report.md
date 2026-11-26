# Phase 1 — Konkordanz-Extraktion und Validierung: Ergebnisbericht

> **Nachtrag 26.11.2026:** Die Validierung bestätigt einen Verweis jetzt auch,
> wenn ≥ 85 % des Bildband-Transkripts in Reihenfolge an der zitierten Stelle
> wiederkehren (Spalte `coverage`). Damit sind alle 69 `weak_match`- und 20 der
> 43 `text_mismatch`-Fälle bestätigt; sie scheiterten nur am Rahmentext
> („In una parte“) bzw. am Textvergleich bei langen Transkripten. Neuer Stand:
> **1 655 verifiziert** (96,6 %), 25 `no_not_found`, 23 `text_mismatch`,
> 11 `no_found`; Review-Liste 59 statt 148 Fälle. Die übrigen Zahlen unten
> beziehen sich auf den Lauf vom 6.7.2026.

Stand: 2026-07-06 · Skripte: `scripts/extract_concordance.py`, `scripts/validate_concordance.py`
Daten: `concordance/concordance.csv` (Extraktion), `concordance/validation.csv` (Prüfergebnis)

## 1. Extraktion (alle 29 Bildbände)

8 212 Verweiszeilen (eine je Münzseiten-Tabelle) wurden extrahiert:

| Status | Anzahl | Bedeutung |
|---|---|---|
| `ok` | **1 714** | vollständiges, geparstes Diaskeué-Zitat |
| `template` | 4 480 | unausgefüllte Vorlage `fol. ???` (Bände 16–28) |
| `empty` | 1 558 | leere DIASKEUE-Zelle (v. a. Bände 1–13, unbearbeitete Seiten) |
| `partial` | 349 | nur Band eingetragen: „Vol. 04, fol." (fast alle in Band 14) |
| `not_identified` | 111 | redaktionell als „ohne Diaskeué-Gegenstück" markiert |

Parserfehler im engeren Sinn: 0 (drei Tippfehler-Varianten von „not identified"
werden erkannt).

## 2. Validierung der 1 714 geparsten Verweise

Jeder Verweis wurde gegen die Diaskeué-XMLs geprüft (Folio/Seite auflösen →
Absatznummer suchen → zitiertes Transkript per Fuzzy-Abgleich verifizieren):

| Ergebnis | Anzahl | Anteil |
|---|---|---|
| **verified** (Textübereinstimmung ≥ 0.80) | **1 566** | **91,4 %** |
| weak_match (0.60–0.80, meist Seitenumbruch im Zitat) | 69 | 4,0 % |
| text_mismatch (Nummer gefunden, Text passt nicht) | 43 | 2,5 % |
| no_not_found (Absatznummer nicht an zitierter Stelle) | 25 | 1,5 % |
| no_found (Stelle gefunden, kein Transkript zum Prüfen) | 11 | 0,6 % |

Verifikationsquote je Bildband: 80 % (Bd 6) bis 98 % (Bd 4, Pilot).
→ **~148 Fälle (8,6 %) brauchen redaktionelle Durchsicht**, der Rest ist
maschinell bestätigt und kann automatisiert verlinkt werden.

## 3. Befunde zur Datenstruktur (wichtig für Phase 2)

1. **Foliierungskonventionen unterscheiden sich je Diaskeué-Band:**
   Band 2 foliiert beide Seiten („fol. 173v"), die übrigen Bände nur Rectos
   („fol. 3" bzw. Band 1 „fol. 3."); Versos tragen nur die gedruckte Seite (P.).
   Die Skripte leiten Versos aus der Seitenfolge ab.
2. **Gedruckte Paginierung (P.) läuft ab Band 3 bandübergreifend durch**
   (Bd 3: 120–642, Bd 4: 643–1127, …, Bd 8: 2235–2690); Bände 1 und 2 zählen
   eigenständig. Die P.-Nummer ist damit als bandübergreifender Schlüssel
   geeignet — Vorsicht nur bei Bd 1/2-Überschneidungen.
3. **DLC-URLs:** Scan-Nummer im `<pb>` = `fulltext`-Nummer der DLC-URL.
   Prüfung der 1 609 URLs: 1 081 korrekt, nur 16 mit falscher Scan-Nummer,
   aber **512 zeigen auf das falsche DLC-Objekt** — Kopiervorlagen-Rest:
   Zitate auf Dia-Band 3 verweisen zur Hälfte auf das Objekt von Band 2
   (`escidoc:102457` statt `escidoc:116617`). 104 URLs (v. a. Dia-Band 4)
   sind nicht prüfbar, weil kein gesichertes DLC-Objekt bekannt ist.
   → Bestätigt die Plan-Entscheidung: **URLs nie von Hand pflegen, immer aus
   der Konkordanz generieren.**
4. **Zitatfehler bei der Bandnummer:** Mehrere `no_not_found`-Fälle zitieren
   „Vol. 04, pag. 135" — Seite 135 existiert nur in Band 2; die Foliobezeichnung
   passt ebenfalls zu Band 2. Solche Fälle sind über die durchlaufende
   Paginierung automatisch korrigierbar (Vorschlagsliste, redaktionell zu
   bestätigen).
5. **Diaskeué Band 5 fehlt** weiterhin in `content/` — Verweise dorthin sind
   derzeit nicht prüfbar (`dia_vol_missing`).

## 4. Phase 2 — Link-Injektion (ausgeführt 2026-07-06)

`scripts/inject_links.py` hat die 1 566 verifizierten Links in beide
XML-Bestände geschrieben (stringbasiert, idempotent, nur Zeilen mit
Status `verified`):

| Maßnahme | Anzahl |
|---|---|
| `xml:id`-Anker auf Bildband-`<pb>` (`mano-vNN-fFOL`) + `@corresp` auf den Diaskeué-Anker | 1 562 |
| `xml:id`-Anker auf Diaskeué-Metadatenblöcken (`dia-vNN-sSCAN-parNN`) | 821 |
| Backlinks `MANO ID – OBVERSE` gefüllt (ersetzt Boilerplate; `cRef` + persistente ThULB-Bild-URL) | 646 Zellen |
| Backlinks `MANO ID – REVERSE` gefüllt | 765 Zellen |
| DLC-URLs in Bildbänden regeneriert (falsches Objekt/falscher Scan) | 467 |

Qualitätssicherung:
- Alle 17 geänderten Dateien sind **wohlgeformt und valide gegen
  `DLC-TEI.rng`**; keine doppelten `xml:id`s.
- **Referentielle Integrität:** 1 562 `corresp`-Ziele und 1 552 `cRef`-Anker,
  0 hängend.
- **Idempotenz:** zweiter Injektor-Lauf verändert kein Byte.
- Zeilenenden bleiben erhalten (Band 14 ist CRLF-codiert!).
- Erneuter Pipeline-Lauf: Verifikationsquote unverändert 91,4 %;
  URL-Abgleich jetzt 1 549 `scan_ok` (vorher 1 081), Rest­fehler nur noch
  in nicht verifizierten Zeilen.

Bekannte Grenzen (in `concordance/inject_warnings.txt`):
- 9 Metadatenblöcke sind leere Stubs ohne MANO-Tabellen (z. B. Dia 2,
  fol. 173v, par. 1) → Anker gesetzt, Backlink-Zelle fehlt; redaktionell
  nachzutragen.
- 2 Folioseiten in Bildband 14 kommen doppelt vor (`007 r`, `162 r`) →
  keine eindeutigen Anker möglich, 4 Verweise ohne `cRef` (URL vorhanden).
- 1 Verweis ohne erkennbare Seitigkeit (Avers/Revers).

## 5. Phase 3 — Vorschlags-Tooling, Review-Liste, Band 5 (ausgeführt 2026-07-06)

### 5.1 Vorschläge für fehlende Verweise (`scripts/suggest_links.py`)

Für die Bildband-Seiten **ohne** Diaskeué-Zitat (1 558 `empty` + 349
`partial`) wurden Kandidaten ermittelt — über zwei Signale: die
Münz-Legende gegen die im Diaskeué-Text zitierten Inschriften, und ein
Positionsfenster zwischen den nächsten *verifizierten* Nachbarseiten
(die Bildbände folgen der Ordnung der Diaskeué):

- **1 091 Seiten mit Kandidaten** → `concordance/suggestions.csv`
  (je bis zu 3 Vorschläge mit Fundstelle, Score und Textanfang)
- davon **390 mit exaktem Legenden-Treffer** (Score 1.00) — sehr sichere
  Fälle, redaktionell nur noch zu bestätigen.

Wichtig: Die Skeleton-Bände **16–28 enthalten keinerlei Metadaten**
(0 × Name, 17 × Legende bei 4 480 Zeilen) — dort gibt es für Automatik
nichts zu greifen. Sobald die Redaktion Legenden einträgt, greift das
Tooling auch dort.

### 5.2 Review-Liste (`concordance/review_list.csv`)

Alle 148 von der Validierung beanstandeten Verweise, angereichert um den
besten Textfund über sämtliche Bände. Ergebnis u. a.: **5 Zitate mit
nachweislich falscher Bandnummer** (Zitat sagt Vol. 4/6/1, der Text steht
mit identischer fol/pag/no in Vol. 2) — automatisch korrigierbar nach
redaktioneller Bestätigung.

### 5.3 Diaskeué Band 5 konvertiert (`scripts/convert_gotha.py`)

`UBW_III_160898_vol05-korr_dlf_fin-000_wz03.xml` (Gotha/Erfurt-Format)
wurde in das content-Format überführt → 
`diaskeuebaende/content/UBW_III_160898_vol05.xml`:

- 350 Seiten, 346 foliiert (Verso-Ableitung), 338 paginiert;
  **P. 1128–1465 schließt exakt an Band 4 (endet 1127) an**
- 751 Absatz-Metadatenblöcke generiert, TN-IDENTIFIER vorbefüllt;
  PHAIDRA-/CENSUS-/MANO-Felder als Platzhalter (bewusst OHNE
  Beispiel-Links — die waren die Kopierfallen-Quelle von Phase 1)
- **wohlgeformt und valide gegen `DLC-TEI.rng`**; von der
  Konkordanz-Pipeline (DiaVolume) vollständig indexierbar
- Mapping empirisch am Bandpaar vol04 (Gotha ↔ content) abgeleitet;
  Details im Skript-Docstring. Schema-Stolperstein dokumentiert:
  `<unclear>` verlangt `@reason` (nicht `@type`), leere `@target` sind
  invalide.

Derzeit zitiert kein Bildband Band 5 (die zugehörigen Bildbände 16 ff.
sind ja noch leer) — die Datei ist Vorleistung für deren Erschließung.

## 6. Phase 4/5 — Rendering und Dashboard (ausgeführt 2026-07-06)

- **TEI-Boilerplate-Rendering:** Die `custom.xsl` beider Bestände rendern
  die neuen Querverweise jetzt klickbar — im Bildband neben jeder
  verlinkten Seitenzahl ein „→ Diaskeué"-Sprung (aus `pb/@corresp`), in
  den Diaskeué-Bänden neben jedem MANO-Backlink ein „→ Bildband-XML"-Sprung
  (aus `ref/@cRef` konstruiert). Per lxml-XSLT verifiziert: Band 4 rendert
  158 Sprünge, Diaskeué 2 rendert 554; die Anker sind als `id` im HTML-DOM.
- **Interaktives Dashboard** (`concordance/dashboard.html`, zusätzlich als
  claude.ai-Artifact publiziert): drei Ansichten — Übersicht (Status je
  Band als gestapelte Balken, Band-Zuordnungstabelle), durchsuchbare
  Konkordanz (Filter Band/Status/Volltext, Detailpanel mit ThULB-Scan- und
  DLC-Links, Kandidaten, Hinweisen), Arbeitslisten (148 Review-Fälle,
  1 091 Vorschläge, exakte Treffer zuerst). Datenstand aus
  `validation.csv`/`suggestions.csv`/`review_list.csv`; bei neuen
  Pipeline-Läufen neu generieren.

## 7. DLC-Migration: seitengenaue Links (ausgeführt 2026-07-06)

Befund nach Nutzerhinweis: Die alte DLC (`dlc.mpdl.mpg.de`, escidoc-URLs)
ist auf einen **Goobi-Viewer unter `dlc.mpg.de`** migriert. Alt-URLs werden
zwar umgeleitet, aber der Resolver verliert die Seitenangabe
(`/fulltext/343`) — Links landeten nur noch auf der Bandstartseite.

Lösung (umgesetzt in `inject_links.py` + Dashboard):
- Neues seitengenaues Schema: `https://dlc.mpg.de/image/{PI}/{Scan}/`.
  Die Goobi-Seitennummer entspricht **1:1 unserer Scan-Nummer** (die
  Seitenlabels der Goobi-Records tragen dieselbe
  „fol. … | P. … | Scan N"-Signatur wie unsere `<pb>`).
- **Alle 1 562 DIASKEUÈ-Link-URLs** in den Bildbänden auf das neue Schema
  umgeschrieben (live verifiziert, HTTP 200 ohne Redirect).
- Persistente Identifikatoren (per Resolver ermittelt):
  Diaskeué Bd 2 = `khi_escidoc_102457`, Bd 3 = `khi_escidoc_116617`,
  **Bd 4 = `khi_escidoc_114757`** (damit ist die offene escidoc-Frage für
  Bd 4 geklärt). Diaskeué Bd 1, 5, 6–8 sind nicht im neuen DLC.
- Bonus: Die **Bildbände 1–12, 29, 30** sind ebenfalls im neuen DLC;
  ihre Seitenlabels entsprechen exakt unseren `pb`-Werten. Das Dashboard
  bietet daher jetzt drei seitengenaue Sprünge je Münzseite:
  Zeichnung (DLC), Zeichnung (ThULB), Beschreibung (DLC).
  Bildbände 13, 14 und 16–28 fehlen im neuen DLC.
- Validator versteht beide URL-Schemata (`fulltext/N` und
  `khi_escidoc_…/N/`).

## 8. Seite-an-Seite-Ansicht der verifizierten Paare (2026-07-06)

`concordance/paare.html` (+ `paare_data.js`, Builder:
`scripts/build_paare.py`) zeigt alle **821 verifizierten Beschreibungen
mit ihren 1 566 Münzzeichnungen** nebeneinander: links Avers/Revers
(IIIF-Scans), rechts das lateinische Transkript (In una parte / In altera
strukturiert) samt Sammlungsangabe, Zitat und DLC-Sprung. Filter nach
Bildband und Volltext; rechte Spalte umschaltbar auf den Diaskeué-Scan.

Technik: Bild-URLs über die IIIF-API des neuen DLC
(`/api/v1/records/{PI}/files/images/{Datei}/full/…`); die Datei je Seite
stammt aus den IIIF-Manifesten (`goobi_manifests.json` — wichtig, weil
z. B. bei Diaskeué Bd 4 Dateiname ≠ Seitennummer). Fallback und Quelle
für Bildbände 13/14: ThULB-IIIF (archive- bzw. dhb-Host). Die Seite ist
eine lokale Datei (kein Artifact — dessen CSP blockiert externe Bilder).

## 9. DLC-Ausfall und Mehrquellen-Strategie (2026-07-06, abends)

Der neue DLC-Server (`dlc.mpg.de`) war am Abend des 6. Juli **komplett
unerreichbar** (Connection refused, von mehreren Netzen aus verifiziert) —
alle DLC-Links liefen ins Leere. Konsequenz: Die Anzeige-Ebene stützt
sich nicht mehr auf eine einzige Plattform:

- **Zeichnungen (Bildbände):** ThULB Jena ist jetzt Primärquelle
  (IIIF, stabil, deckt alle 1 566 Seiten ab); DLC/Goobi ist Fallback.
  Klick auf eine Zeichnung öffnet den ThULB-Viewer.
- **Beschreibungen (Diaskeué):** Neu erschlossen: **Phaidra (Univ. Wien)**
  hat jede Diaskeué-Seite als eigenes Objekt digitalisiert
  (Bücher: Bd 2 = `o:529257`, Bd 3 = `o:529640`, Bd 4 = `o:530104`).
  Jede Karte/Detailansicht bietet „Beschreibungs-Scan bei Phaidra"
  zusätzlich zum DLC-Link. (Phaidra ist bot-geschützt — als Link im
  Browser zuverlässig, Bild-Hotlinking nicht; deshalb kein
  eingebettetes Phaidra-Bild.)

  **Wichtiger Datenbefund (Korrektur vom selben Abend):** Die
  `PHAIDRA-ID`-Verweise in den Diaskeué-Metadatenblöcken sind
  **systematisch verschoben** (Bd 2: −3, Bd 3: +4, Bd 4: +1 Seiten) —
  Links daraus führten auf falsche Seiten. Die korrekte Zuordnung wurde
  über die `haspart`-Seitenlisten der Phaidra-Bücher (API
  `/api/object/{pid}/info`) und die Offsets Phaidra-Seite = Scan +5/−4/+4
  (Bd 2/3/4) neu aufgebaut und **pro Band an zwei entfernten Stellen
  durch Bilddownload verifiziert** (z. B. Bd 2 Scan 343 → o:529605 zeigt
  „Aug. Aurea", P. 173 ✓; Bd 3 Scan 30 → P. 223 ✓; Bd 4 Scan 30 → P. 668 ✓).
  `concordance/phaidra_map.json` enthält jetzt die verifizierte Karte
  (1 335 Seiten). **TODO Redaktion:** Die fehlerhaften `PHAIDRA-ID`-Zellen
  in den XML-Bänden (~6 300 Blöcke, auch Bd 1 und 6–8) sollten in einem
  eigenen Injektor-Lauf aus dieser Karte regeneriert werden.
- **`paare.html`** erkennt einen DLC-Ausfall zur Laufzeit (Testbild-Probe)
  und blendet einen Hinweis ein; Diaskeué-Scans ohne erreichbare Quelle
  zeigen eine Erklärung statt eines kaputten Bildes.

Die seitengenauen DLC-URLs in den XML-Bänden bleiben korrekt — sobald
der Server wieder läuft, funktionieren sie unverändert.

**Anhaltender Ausfall:** dlc.mpg.de blieb auch im weiteren Verlauf des
6. Juli offline (Connection refused, mehrfach und von zwei Netzen
geprüft). Die Oberflächen kennzeichnen das jetzt aktiv: `paare.html`
graut DLC-Links bei fehlgeschlagener Erreichbarkeits-Probe automatisch
aus („— derzeit offline"); das Dashboard trägt einen datierten Hinweis
und dämpft die DLC-Knöpfe (Flag `DLC_DOWN` im Skriptkopf — beim
nächsten Datenlauf prüfen und ggf. auf `false` setzen). Funktionierende
Wege: Zeichnungen über ThULB, Beschreibungen über Phaidra.

**Entwarnung mit Einschränkung (7. Juli 2026):** dlc.mpg.de ist wieder
erreichbar; die seitengenauen Links funktionieren im Browser wieder
(Dashboard-Flag `DLC_DOWN` auf `false` zurückgesetzt). Der Server steht
jetzt aber hinter einem **Bot-Schutz (Anubis)** — mit Folgen:

- Browser bekommen beim ersten Zugriff eine JS-Challenge, danach laufen
  die Seiten normal. Alle Links in XML, Dashboard und `paare.html`
  bleiben gültig.
- **DLC-Bilder lassen sich nicht mehr in fremde Seiten einbetten:** Für
  Bild-Anfragen aus eingebetteten Kontexten kommt die Challenge-HTML
  statt des Bildes (das Anubis-Cookie ist `SameSite=Lax` und wird
  cross-site nicht mitgesendet) — derselbe Effekt wie bei Phaidra.
  Betroffen: der Diaskeué-Scan-Modus von `paare.html` und die
  DLC-Fallbacks der Zeichnungen.
- Cross-Site-`fetch` bricht Anubis auf Netzwerkebene ab; ein echter
  Ausfall ist von der Blockade aus einer eingebetteten Seite heraus
  **nicht unterscheidbar**.
- Während der automatisierten Tests begann der Server, Verbindungen
  von der Test-IP ganz zu verweigern (Connection refused) — mutmaßlich
  eine automatische IP-Sperre gegen Bot-Verkehr. Rückblickend folgte
  auch der „Ausfall" vom 6. Juli unmittelbar auf die Harvest- und
  Verifikationsläufe (~1 600 Anfragen) und war wohl dieselbe Sperre,
  kein Serverausfall.

Umgesetzt in `paare.html`: Die Probe entscheidet nur noch, ob Scans
eingebettet werden können; falls nicht, zeigt der Scan-Modus pro Karte
eine Erklärung mit Phaidra-/DLC-Link, statt hunderte scheiternde
Bild-Anfragen abzusetzen. Das automatische Ausgrauen der DLC-Links
(„— derzeit offline") und das Offline-Banner sind **entfernt** — die
Erkennung dahinter ist durch den Bot-Schutz unzuverlässig geworden und
hatte funktionierende Links als offline markiert.

Empfehlung für künftige Skript-Läufe: Massenanfragen gegen dlc.mpg.de
vermeiden bzw. stark drosseln (IP-Sperre!); für maschinelle Bild- und
Datenbezüge ThULB-IIIF und die lokalen Manifest-Caches nutzen. Nebenbefund:
Der ThULB-`archive`-Host leitet IIIF-Anfragen neuerdings per 301 auf den
`dhb`-Host um — Browser folgen dem transparent, Skripte sollten Redirects
zulassen.

## 10. Nächste Schritte (Redaktion)

1. Redaktion: `suggestions.csv` (390 sichere Fälle zuerst) und
   `review_list.csv` (148 Fälle, davon 5 Bandnummern-Korrekturen)
   abarbeiten; bestätigte Vorschläge als DIASKEUE-Zitate eintragen,
   dann Pipeline erneut laufen lassen (extract → validate → inject).
2. Klären: korrekte `escidoc`-IDs für Diaskeué-Bände 1, 4, 5, 6–8 (DLC
   „myvolumes") und Phaidra-Objekt für Band 5.
3. Titel-Platzhalter der Diaskeué-Header („HIER DEN TITEL EINGEBEN!")
   befüllen — betrifft auch den von Band 4 geerbten Header von Band 5.
4. Census-Spiegelung auf die Diaskeué-Seite (Feld-Semantik klären).
