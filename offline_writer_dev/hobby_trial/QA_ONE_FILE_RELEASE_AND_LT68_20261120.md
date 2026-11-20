# K-Multi Hobbydepot: Ein-Datei-Abschluss und echte Sperrnachweise
Datum: 20.11.2026. Geltung: **nur neuer K-Multi-Entwicklungszweig**. Keine Änderungen oder Ausführung des alten K0.

## Was wirklich implementiert wurde
1. `kmulti_hobby_bridge.py` liest genau die vom Hobbydepot-WordPress exportierten 3 Original-FAQ-Aufträge im `WP_K0_UPLOAD_PACKAGE_V1`, liest die signierten Identitätsdaten, lässt Portal und 5 Felder unverändert.
2. `kmulti_single_release.py` erzeugt **exakt eine** JSON-Datei für den unveränderten WordPress-Rückimport `PFERDE_ATELIER_WORDPRESS_IMPORT_V1` (alte technische Kennung, KEIN Pferde-Fachinhalt und KEIN K0-Aufruf) **nur, wenn** das zugelassene eigene Hobby-Regelbuch, echte Fakten-/Autoren-/Regel-/LanguageTool-Belege sowie eine überprüfbare, vertrauenswürdige QA-Ausstellersignatur vollständig gebunden sind.
3. **Eine einzige fachliche Prüfung.** Nach dem signierten inhaltlichen K-Multi-Prüfbeleg baut die letzte Station nur die acht Transportfelder pro Artikel in ihrer ursprünglichen Reihenfolge. Sie entscheidet Kategorie, Typ, Titel und Inhalt nicht nochmals.
4. `kmulti_lt68.py`: eigene K-Multi-Sprachprüfstelle für die **unveränderte** vorgesehene LanguageTool-6.8-Binärdatei, SHA256 `2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8`. Ein Java-Prozess pro Artikelstapel; sichtbare Textauszüge separat je Artikel zugeordnet. Fehlt die Binärdatei oder stimmt deren SHA nicht, ist **kein PASS** möglich. Ein tatsächlicher Java-Aufruf mit echter LT68-Binärdatei wurde noch **nicht** ausgeführt.
5. Echte Testausführung mit Original-PSERC-PHP-Importer `normalizePayload` aus der unveränderten Hobbydepot-Plugin-ZIP 0.4.24.18: synthetisch zertifizierter **Transport-Test** mit 3 Original-Artikeln: `PSERC_SYSTEM4_PAYLOAD_VALID`, 3 Entwürfe, `publish_allowed=false`. Keine echte WordPress-Datenbank verändert.

## GitHub-Testlauf
- **Aktuellster echter erfolgreicher GitHub Actions-Lauf:** https://github.com/hallo-netizen/k0-multiportal/actions/runs/44795751133
- 31 originale K-Multi-Bridgetests, **24** Tests zum Ein-Datei-Release und zur signierten Ausstellerprüfung, **7** Tests zur LT68-Anbindung – alle PASS.
- Zusätzlich lokal 1 originale PHP-Importer-Kompatibilitätsprüfung PASS (unveränderte Original-Hobby-PHP-Dateien, keine WP-Schreiboperation).
- Positive Freigabeprüfung verwendet **ausschließlich kurzfristig im Test generierte Schlüssel und simulierte QA-Receipts**; sie beweist die Dateitransport-/Sicherheitslogik, **nicht** echte Artikelqualität. Diese Schlüssel und Test-Freigaben sind nie als Produktivregeln ausgegeben worden.
- Tatsächlich vorhandenes Regelbuch: `NOT_APPROVED_OFFLINE_ONLY_NO_WRITER`, deshalb reales K-Multi-Freigabeergebnis `BLOCKED_NO_WORDPRESS_IMPORT_FILE / HOBBY_FORMAL_RULEBOOK_NOT_APPROVED`.
- GitHub-Aufgabe testet absichtlich, dass **keine** scheinbar fertige WordPress-Datei aus den derzeit nicht freigegebenen Textentwürfen entsteht.

## Noch nicht technisch erbracht
- **Vollständig eigener K-Multi-Writer:** 3 Textentwürfe wurden als ChatGPT-Autorenprobe geliefert, nicht autonom in GitHub erstellt. Keine produktive Autorfreigabe.
- **Echte unabhängige Faktenprüfung:** ein 121er Quellenkatalog wurde geladen, aber kein vollständig bestätigter K-Multi-Fakten- und Autorenbeleg ausgestellt.
- **Aktiviertes Hobby-Regelbuch:** alle fünf sind noch Vorschläge mit formal offenen Werten. K-Multi-Produktionsbindung weiterhin `NO_VALUES_BLOCKED`, `production_enabled=false`. Die 121 aktuellen Regeln (=114 HARD) sind registriert, aber nicht vollständig von K-Multi-Originalcheckern ausgeführt.
- **Echtes LanguageTool 6.8:** weder geprüfter JAR-Bestand vorhanden noch echter 6.8-Lauf belegt. Simulationen nicht als echte LanguageTool-Prüfung ausgeben.
- **Echte endgültige WordPress-Rückgabe:** deswegen noch keine freigegebene Nutzer-Importdatei, obwohl das korrekte einzelne Transportformat wirklich geprüft wurde.

## Zielvertrag nach weiterer technischer Fertigstellung
EINE unveränderte bestehende WordPress-Auftragsdatei -> K-Multi gemeinsame Faktenrecherche mit Owner-Receipt -> genau EIN eigenständiges passendes Hobby-Typregelbuch -> unabhängige Autorenschaft -> **einmalige** vollständige Inhalts- und LT68-Qualitätsprüfung -> genau EINE finale `.json` für **Texterstellung > Rückimport** im Chat. Kein K0-Start, kein zweiter MINI-Schritt, keine neuen WordPress-Plugins. Das bisherige MINI ist abgeschlossen und die drei Originalaufträge dürfen nicht neu entschieden werden.

Verbindliche Quellen:
- Neues K-Multi-Repositorium: `hallo-netizen/k0-multiportal`, Zweig `k0-offline-rule-bindings-20261027`.
- Module und Tests: `offline_writer_dev/hobby_trial/`.
- Eigene Hobby-Regelbücher: `offline_rules/portal_bindings/hobby_depot/proposals_20261120/candidate_complete_books/`.
- Kein PHP-Plugin oder ursprüngliches K0-Repo verändert.
