# K-Multi – Schreiberentwicklung, einzelnes laufendes Arbeitsprotokoll (19.11.2026)

## Schritt 1 – verbindliche Quellen im Original geprüft
- Zielvertrag **universelle Texterstellung**: `hallo-netizen/affiliate-pferdeportal:work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/EIGENTUMSSCHUTZ/TEXTERSTELLUNG/ZIELVERTRAG_UNIVERSELLE_TEXTERSTELLUNG_20261118.md` (Git-Blob `792c4b24e23081a1a59a62a82971e805c7a03cd7`).
- Zielvertrag **Schreibablauf und Qualität als Originalreferenz**: `hallo-netizen/affiliate-pferdeportal:konzept0-portal-neutral-20261002/K0_GOAL_CONTRACT.json` (`36091abee777eea35a031032a94cd3a44408791e`).
- K-Multi-Konzept/Ist: `hallo-netizen/k0-multiportal/README.md` (`c503ba7a7c049b65a87c7e421c2a714832bb4558`), `offline_rules/README.md` (`8f48aca251b3068dc041e8b272107610d806934a`), `offline_rules/OFFLINE_WRITER_INTEGRATION_V9.json` (`68d99c26cc819eadec2f16c342b1816b5a8420f3`), `offline_rules/OFFLINE_RULE_BINDINGS.json` (weiterhin gesperrt).
- Hab-Sondervertrag: `offline_rules/portal_bindings/hab_und_bewahr/CURRENT_STATE.md`; fünf volle autarke Hab-Regelbücher; unter altem 0.4.31.6-Plugin nur vier der fünf neuen Artikelartnamen erreichbar.

## Schritt 2 – echte Lücken, nicht geschätzt
- Beide K-Multi-Zweige geprüft: Kein ausführbarer vollständiger Artikelschreiber. Alte Quellen in Quarantäne sind ausdrücklich **nicht ausführbar und dürfen dort nicht direkt gestartet** werden.
- `OFFLINE_WRITER_INTEGRATION_V9.json` weist 177 frühere **Offline-Tests** aus, aber `full_original_k0_writer_station_run=false`, `production_ready=false`.
- Fünf freigegebene Hab-Regelbücher: eigene Text- und Formatregeln; keinesfalls global Pferdeatelier-`RULE_VALUES.json` zur Produktion von Hab-Texten verwenden.
- Ausgabe: ausschließlich WordPress-**Entwürfe**, kein Publish, keine WordPress-Verbindung, keine kostenpflichtige DataForSEO-Abfrage ohne Genehmigung.

## Schritt 3 – Arbeitsentscheidung und Abnahmekriterien
1. Originalen nachprüfbaren Engine-Code unter `offline_writer_dev/` **getrennt und unverändert** als neue Arbeitskopie sichern; die Quarantänequellen im bisherigen Ort nicht ausführen oder überschreiben. Ziel: keine verkürzte Neuimplementierung oder neue fachliche Prüfstufen.
2. Einen einzigen neuen portalfesten Einstieg verwenden: Auftragsdatei → vorhandene Hab-Fünffeld-Brücke → genau ein freigegebenes Hab-Regelbuch → ursprüngliche vollständige, einmalige Text-/Sprachprüfung → WordPress-Entwurfsimportdatei. Keine erfundenen Inhalte/Fallbacks.
3. Vor Textgenerierung sicherstellen: neue Engine darf keine Pferde-Regelwerte, fremde WP-Kategorien, historische Kategorien als aktuelle Daten oder alte Portalregister zur Freigabe benutzen.
4. Echte End-to-End-Abnahme bedarf laufendem Writer mit realer Recherche, LanguageTool 6.8, sämtlichen Text-/Link-/Sprachprüfungen und echtem WordPress-Entwurfsformat. Kopie oder Syntaxprüfung allein ist **kein** Artikelerfolg.
5. Der Nachfolger ergänzt hier für **jeden** Schritt Datum, Quell-/Ziel-Dateien, Quell-Blob-SHA, Testbeleg, offene Grenze. Bestehende K0-/K-Multi-Produktionsdateien, Plugins und WP bleiben unverändert.

**Schritt 3 Status: Vorbereitung geprüft; Arbeitskopie und Tests folgen. Keine Produktionsfreigabe.**
