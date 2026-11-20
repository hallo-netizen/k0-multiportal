# Hobbydepot / Hobbyrausch – K-Multi Textregelbücher, Konzeptstand 20.11.2026

**Status: FACHLICHER ENTWURF, NICHT FREIGEGEBEN. KEINE PRODUKTION.** In diesem Ordner wurden die fünf eigenständigen Hobby-Regelentwürfe auf ausdrücklichen Prüfauftrag erstellt; keine Änderung am bestehenden K0, an Hab-Büchern oder an `OFFLINE_RULE_BINDINGS.json`.

## Maßgebliche bestehende Verträge
- [Universeller Texterstellungsvertrag](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/EIGENTUMSSCHUTZ/TEXTERSTELLUNG/ZIELVERTRAG_UNIVERSELLE_TEXTERSTELLUNG_20261118.md): ein WordPress-Keyword-Owner, eine MINI-Artikelart/Kategorie-Entscheidung, genau fünf unveränderte Metadatenfelder, nur WordPress-Entwürfe
- [Verbindlicher neuer Portalregel-Produktionsweg](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/EIGENTUMSSCHUTZ/TEXTERSTELLUNG/BEITRAGSARTEN_HAB_V1/100_NEUER_PRODUKTIONSLAUF_PORTALEIGENE_REGELN_VERBINDLICH_20261119.md): gemeinsame Quellen-/Faktenrecherche **vor** der Portal-/Artikelart-Weiche, dann ein vollständiges eigenständiges Regelbuch pro Artikel, einmalige QA, alter K0 unberührt
- [K-Multi Arbeitsstand](https://github.com/hallo-netizen/k0-multiportal/blob/k0-offline-rule-bindings-20261027/offline_writer_dev/ZIELVERTRAG_KONZEPT_ABGLEICH_20261119.md): der neue Writer und LanguageTool 6.8 noch nicht im echten K-Multi-E2E freigegeben

## Vollständige Quelle/Kategorieprüfung
Der aktuelle WordPress-MINI-Export `texterstellung-mini-gespeicherter-auftrag.json` vom 20.11.2026 (09:40:38 UTC) enthält **3.520 eindeutige WordPress-Kategorie-IDs**. Der Original-PSTE-Readback bestätigt 2.241 produktive Kategorien im Seitenbaum über 454 Portal-Seiten, 113 quarantänisierte und 1.166 ausgefilterte Kategorien. 8 Kapitel: Fertigen 452, Sammeln 423, Bewegen 287, Forschen 265, Technik 262, Pflanzen 192, Gestalten 188, Tiere 172. All diese IDs einzeln geprüft, keine automatische Artikelart gesetzt.

In den 2.241 gültigen Kategorien befinden sich unter anderem 379 Kategorievarianten FAQ, 379 Vergleich, 375 Beratung, 363 Anschaffung, 154 Einstieg, 34 Erhaltung und 15 Pflege. **Eine Kategorievariante ist NICHT die Artikelart.**

**Magazin:** WordPress-SEITEN `magazin` und `journal` existieren. Das aktuelle Original-MINI hat `magazine_categories: []`, also **keinen freigegebenen bestehenden post-category-Term**. MAGAZIN bleibt nur die Route. Es darf kein künstlicher Magazin-Slug erzeugt werden.

## Die fünf vorgeschlagenen eigenständigen Schreibtypen
1. [Ratgeber & Wissen](10_RATGEBER_WISSEN.json) – Orientierung, Einstieg, Kosten, Fachwissen und Hilfe bei echter Auswahl
2. [FAQ](20_FAQ.json) – eine konkrete Frage, direkte sachliche Antwort
3. [Anleitung & Pflege](30_ANLEITUNG_PFLEGE.json) – Projekte, Praxis, Pflege/Erhaltung mit sicheren Schritten; keine zweite „Pflege“-Entscheidung
4. [Vergleich](40_VERGLEICH.json) – echte gleichkriterielle Alternativen, keine erfundenen Sieger
5. [Porträt & Bericht](50_PORTRAET_BERICHT.json) – dokumentierte ungewöhnliche Hobbys, reale Projekte, Ereignisse und sachliches Journal

**[Manifest und Verwendungs-Sperre](MANIFEST_REVIEW_ONLY.json)**. Jedes der fünf eigenständigen Bücher enthält dieselben 16 **nur vorgeschlagenen** allgemeinen Hobby-Schreib-/Quellen-/Sprachregeln als eigenen Dateninhalt sowie eigene Typregeln. Keine Laufzeitverbindung zu Pferde- oder Hab-Fachwerten.

Die aktuellen fünf WordPress-MINI-Typen sind `Beratung, FAQ, Pflege, Vergleich, Anleitung`. Die **neuen** fünf Typen aus diesem Entwurf sind **nicht deckungsgleich**. Niemand darf bestehende signierte fünf Felder nachträglich umdeuten. Nach fachlicher Freigabe muss die neue Typauswahl **einmal am bestehenden WordPress-MINI-Owner** erfolgen, nicht beim Writer als Nachentscheidung. Die drei schon gültigen Hobby-Bogenschießen-Aufträge bleiben Original-K0-Aufträge.

## Bewusst offen
- Klare Freigabe dieser **fünf** Solltypen und der exakten formalen K-Multi-Regelwerte (Länge, Tabellen, Links, Fazit). Alte Hab/Pferde-Quoten nicht ungefragt aktivieren.
- Der aktuelle eigenständige K-Multi-Writer hat **keinen** positiven realen Recherche→Writer→LT6.8→WordPress-Entwurf-Lauf für Hobby. `OFFLINE_RULE_BINDINGS.json` behält `hobby_depot: NO_VALUES_BLOCKED`, `production_enabled=false`.
- Magazin-**Beitragskategorie** read-only nachweisen; die Seite `magazin` ist kein technischer Ersatz.
- Die 113 quarantänisierten Kategorien bleiben blockiert. Die 1.166 ausgefilterten nicht ungeprüft freigeben.
- **Nur bei Freigabe**: komplette Original-Regelstruktur eigenständig pro Typ bauen, einzigen Selector anschließen, Volltext-/LT6.8-/Entwurf-Positiv- und Negativtests, danach Realtest. Keine neue Pluginversion oder zusätzliche DataForSEO-Anfrage aus dieser Dokumentation.

## Tatsächliche Prüfung
Sechs neue GitHub JSON-Artefakte einzeln erneut eingelesen: **6/6 valide**, alle fünf Bücher besitzen je 16 vollständige eigene redaktionelle Vorschlagsregeln, tragen gleiche Portal-ID und `authoring_allowed=false`; aktive K-Multi-Produktionsbindung bleibt gesperrt (**7/7 Prüfungen bestanden**). Die maschinenlesbare Aufstellung aller 3.520 Original-Kategorien wurde separat als nutzerverfügbarer JSON-Prüfbericht erstellt (nicht als Produktionskategorienliste zurück ins WordPress importieren).


## Vervollständigung 20.11.2026 – Originalquellen 121 statt 117

- Die 5 eigenständigen Hobbydepot-Vollquellen-Kandidaten liegen unter [candidate_complete_books/](candidate_complete_books/) – jeder enthält **vollständigen aktuellen K-Multi-Katalog (121 Regeln, 114 HARD)**, vollständige gemeinsame Feldrichtlinie/Prüfreferenz, 16 eigenständige allgemeine Hobby-Sprach-/Inhaltsregeln und eigenständige Typvorgaben. Keine Laufzeit-Abhängigkeit von Hab-/Pferde-Fachbüchern.
- **Wichtiger echter Originaldelta:** Die in den Hab-Fachbüchern eingebettete ältere Katalogkopie hat nur 117 Regeln; es fehlen gegenüber dem aktuellen 121er-Original vier HARD-Regeln: `heading.target_phrase_control`, `title.colon_forbidden`, `title.keyword_required`, `type.question_mark_policy`.
- Die Pferdeatelier-Formalwerte (750–900 Wörter usw.) sind ausdrücklich **Referenz und nicht automatisch gültige Hobby-Regel**. Exakte Formatwerte, K0→K-Multi-Zuordnung und eigener Writer bleiben bis zur fachlichen und technischen Freigabe offen.
- [GitHub-Rücktest 56/56 PASS](CANDIDATE_COMPLETE_BOOKS_READBACK_QA_20261120.json): 5 vollständige Dateien erneut gegen den Originalkatalog/Feldpolitik/Prüfumfang eingelesen; keine fremde Fachwerte-Aktivierung, alter `NO_VALUES_BLOCKED` bleibt.
- Echter lokaler Offline-Preflight der Nutzerdaten: **23/23 PASS** mit allen 3.520 WordPress-Term-Zuständen und einer unveränderten signierten K0-Datei mit drei Artikeln. Nicht als K-Multi-E2E ausgeben.
- **Keine produktive Freigabe, keine Pluginänderung, keine DataForSEO-Anbieteraufrufe, kein durchgeführter echter K-Multi-Writer/LT68-Durchlauf.**


## Konkrete Formempfehlungen je Typ (NOT_APPROVED)

Die fünf Quellen-vollständigen Hobby-Kandidaten führen jetzt **jeweils eigene vorgeschlagene Werte** für Länge, H2, Links, Listen, Tabellen und Schluss. Dies sind redaktionelle **Vorschläge**, keine erlaubte Abweichung von K0 und keine aktive K-Multi-Qualitätsgrenze:

| Typ | Wörter (Vorschlag) | H2 (Vorschlag) | Schluss |
| --- | ---: | ---: | --- |
| Ratgeber & Wissen | 800–1.100 | 3–5 | Fazit vorgeschlagen |
| FAQ | 500–800 | 2–4 | Kurzabschluss ohne Fülltext; Fazit noch zu entscheiden |
| Anleitung & Pflege | 700–1.100 | 3–5 | Fazit vorgeschlagen |
| Vergleich | 850–1.100 | 3–5 | Fazit vorgeschlagen |
| Porträt & Bericht | 650–1.000 | 2–5 | Natürlicher Schluss, keine künstliche Fazit-Pflicht |

Für alle Typen: höchstens 3 wirklich sinnvolle interne Links, keine Fülllinks; Quellen und redaktionelle K0-/Hab-Fachregeln niemals als Fallback in Hobby. Der 121er-Katalog enthält aktuell 114 HARD-Regeln, doch erst ein technisch getester neuer Writer darf nach expliziter Freigabe hobbyeigene Zahlen dazu verwenden.

**Aktueller Rücktest:** [66/66 PASS nach zusätzlicher Prüfung der Formatentwürfe](CANDIDATE_FULL_FORMAL_READBACK_QA_20261120.json). Dieser Test beweist Regelvollständigkeit, Formatentwurf, Portaltrennung und Produktionssperre, **nicht** tatsächliche Textqualität oder LanguageTool.
