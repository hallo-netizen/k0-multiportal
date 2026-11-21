# Hab & Bewahr – K-Multi – Originalablauf vollständig geprüft (21.11.2026)

## Was tatsächlich geändert und ausgeführt wurde

**Originaleingang in GitHub:** Lauf [44941164877](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44941164877) – 3/3 ursprünglich hochgeladene Hab-&-Bewahr-Aufträge validiert und unverändert in die gemeinsame Recherchevorbereitung übernommen. **Dieser GitHub-Lauf war keine erfolgreiche Artikelproduktion.**

**Zusammenhängender QA-Lauf:** Im **bestehenden Entwicklungszweig** `k0-offline-rule-bindings-20261027` wird eine neue Gesamtprüfung des ORIGINAL-K-Multi-Eingangs, der bestehenden Original-Recherchefunktionen, des Hab-Regelbuch-Selectors, der bestehenden Hab-Writer-Sperre, des Original-LanguageTool-Adapters und des bisherigen signierten Freigabegates durchgeführt. Sie erzeugt das maschinenlesbare Artefakt `KMULTI_HAB_CURRENT_FULLCHAIN_AUDIT_NOT_IMPORT.json`; keine WordPress-Importdatei wird als erfolgreich ausgegeben, solange echte Belege fehlen.

**Korrektur im vorhandenen Hab-Bridge-Modul:** Die bisherige offline ausschließlich für alte Regressionstests gedachte Liste von 285 historischen Kategorien blockierte reale aktuelle WordPress-Kategorie-Slugs bereits beim ersten Hab-Auftrag. Die bestehende `bind_hab_batch` kann nun optional die **bereits geprüfte aktuelle Original-WordPress-Eingangszuordnung** übernehmen. Quelle, Titel, Kategorie, Artikeltyp und Planplatz werden in dieser Funktion unverändert verglichen. Der frühere Offline-Fixture-Weg ist erhalten; sämtliche 13 alten Hab-Tests bestanden. Die neuen 3 Originalkategorien durchlaufen den aktuellen Zuordnungsweg 3/3; keine Schreib-/Veröffentlichungsfreigabe.

**Korrektur im vorhandenen Quellenprüfer:** Die nachweislich offizielle Website der Polizeilichen Kriminalprävention der Länder und des Bundes `polizei-beratung.de` ist als Quelle **ausschließlich für Hab & Bewahr** zulässig. Fremdseiten, verwechslungsfähige Domains, falsche Portale und unzulässige Privatquellen bleiben gesperrt. Die Zulassung eines Quellenbetreibers **ist kein Faktenbeleg** und markiert keine Recherche als fertig.

## Harte technische Gegenprobe mit den 3 echten Originalaufträgen

| Originalstation | Nachgewiesenes Ergebnis |
|---|---|
| WordPress-Quelle, Identitäten, Prüfsummen | PASS, 3/3 |
| Automatische Portalzuordnung und Artikelarten | PASS, Hab-Ratgeber / Hab-Vergleich / Hab-Ratgeber |
| WordPress-Originalkategorie, nicht historische 285 | PASS, 3/3 nach Korrektur des Hab-Bridge-Moduls |
| Vorbereitung derselben neutralen Faktenrecherche | PASS, Forschungsaufträge erzeugt |
| Vollständiger echter Faktenrecherchebeleg | **OFFEN**, nicht vorgetäuscht |
| Hab-Regelbücher (Datei- und Integritätsprüfung) | PASS als unfreigegebene Dateien, 2 betroffene Bücher |
| Original-Hab-Writer / Schreibfreigabe | **BLOCKIERT**, Originalcode wirft ausdrücklich `REAL_RESEARCH_FULL_WRITER_LANGUAGETOOL_AND_WP_DRAFT_QA_NOT_READY` |
| Tatsächlich ausgeführte Hab-Sprachprüfung | **0 Artikel**, da keine vom K-Multi-Writer erstellten Texte vorhanden |
| Tatsächlich ausgeführte Hab-Inhaltsregeln | **0 von 110 HARD-Regeln je Artikel**, kein falscher PASS |
| Unabhängige signierte Hab-Endfreigabe | **BLOCKIERT**, vorhandenes Finale ist auf Hobby und echte vertrauenswürdige QA-Nachweise beschränkt |
| Verifizierte WordPress-JSON für 3 Hab-Artikel | **NICHT ERSTELLT** |

### Regelkatalog-Unterschied (noch nicht entschieden)

Der aktuelle geteilte K-Multi-Katalog zählt **121** Regeln, die bereits freigegebenen Hab-Bücher enthalten **117** Regeln (**110 HARD**). Die vier im gemeinsamen Katalog zusätzlich vorhandenen Kennungen sind `heading.target_phrase_control`, `title.colon_forbidden`, `title.keyword_required`, `type.question_mark_policy`. Es ist bislang **nicht nachgewiesen**, dass deren Ausführung in der zentralen Hab-Qualitätsprüfung verbindlich abgedeckt oder berechtigt ausgeschlossen wurde. Daher keine Gesamtabnahme behaupten.

### Wirklich ausgeführte technische Tests

- 25 neue Hab-Tests an tatsächlichem Originalcode und denselben drei Original-WordPress-Aufträgen: gültiger Eingang, unveränderte fünf Felder, echte/alte Kategorien, aktuelle Bridge, korrekte Artikelart, manipulierte Kennungen, Quellenprüfsperren, fehlende Recherche, signierte Freigabe und **kein** unzulässig erzeugtes Importartefakt.
- 13 ältere Hab-Bridge-/Regelbuch-Tests unverändert bestanden.
- 5 neue Quellen-Domain-Tests und ursprüngliche K-Multi-Quellen-/Eingangsprüfungen lokal bestanden.
- Originale Sprachprüf-Adapter-/signierte Release-Sperrtests in GitHub ausgeführt; deren hypothetische Testzertifikate sind ausdrücklich **keine echten Hab-Artikelzertifikate**.
- Alle Tests im bestehenden GitHub-K-Multi-Projekt. Kein K0, keine WordPress-Plugin-Änderung, keine kostenpflichtigen API-Abfragen.

## Warum kein WordPress-Import ausgegeben wird

Der neue K-Multi besitzt trotz der nachgewiesenen technischen Eingangsschritte noch **keine abgeschlossene Hab-Autorenschaft**, keinen vollständigen Recherche-Faktenbeleg für diese drei Artikel und keine tatsächlich ausgeführte signierte Vollregelprüfung. Einen vorgetäuschten QA-PASS oder ein aus fremdem/alter K0 abgeleitetes JSON auszugeben wäre ein schwerer Vertragsverstoß.

**Nächste bereits identifizierte Entwicklungsarbeit im originalen K-Multi:** Fakten-Owner zur echten Freigabe ausbauen, eine autorisierte Hab-Schreib-/Reparaturstation anbinden, 121/117-Regelkonflikt ohne Doppelprüfung entscheiden, echte LT68- und Vollregelprüfungen auf tatsächlichen drei Artikelkörpern ausführen und erst dann ein signiertes WordPress-Draft-JSON freigeben. Die aktuelle Gesamtprüfstrecke meldet diese Abbruchpunkte jetzt verbindlich und maschinenlesbar.

## Abschluss GitHub-CI
- Echter Gesamttestlauf: https://github.com/hallo-netizen/k0-multiportal/actions/runs/44942514015
- Commit: `312646befd0d3dd187480f87dbcadd21d4f7c23c`
- **178 echte technische Unittests**, vier Gruppen (32 + 68 + 25 + 53), alle bestanden. Getrennter Test der bestehenden Sprach-/Freigabesperren; **nicht 178 Artikelprüfungen**.
- Original K-Multi Eingang: https://github.com/hallo-netizen/k0-multiportal/actions/runs/44941164877, 3/3 Originalaufträge.
- Finaler Zustand: **keine** signierte Hab-Artikelproduktion, **keine** WordPress-Importdatei, Writer-Release bleibt gesperrt.
