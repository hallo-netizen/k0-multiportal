## Schritt 9 – die gemeinsame Rechercheeinheit angeschlossen (19.11.2026)

Die existierende erste Schiene `kmulti_common_research_entry.py` ruft jetzt die **eine** generische Belegverarbeitung `kmulti_shared_research_evidence.py` auf. Der Original-Fünffelderauftrag bleibt unverändert. **Keine** Portal- oder Artikelartregeln werden vor der Quellenprüfung geladen. Einzelne Webseiten werden pro Recherchecharge nur einmal nachgefragt.

**Nachweis:** 12/12 echte lokale Python-Tests PASS (8 Beleg-Einzeltests + 4 kombinierte Schienentests); die vom GitHub-Büro verwendeten Source-/Test-Dateien stimmen via Git-Blob-Prüfsumme exakt mit den ausgeführten lokalen Dateien überein. Nachweis: `QA_SHARED_RESEARCH_RAIL_INTEGRATION_20261119.json`.

**Bewusste technische Sperre:** Die Quelle in den Tests ist synthetisch, und ein unabhängiger *echter* Quellenabruf/Qualitätsentscheid ist noch nicht angeschlossen. Daher bezeichnet der Belegstatus lediglich den Offline-Textabgleich und niemals eine fertige Recherche oder einen freigegebenen Artikel. K-Multi-Writer, LanguageTool, WP-Import, kostenpflichtige Provider und sämtliche Produktionsbindungen blieben unangetastet. Kein Eingriff in K0.

**Nächster Schritt:** Echten vertrauenswürdigen Quellenabruf mit Qualitätsentscheidung an den vorhandenen einzigen Recherche-Owner binden; danach erst mit echt geprüften Belegen die erste Textregelweiche öffnen. Kein zweiter Prüfer.
