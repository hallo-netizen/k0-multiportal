# K-Multi START — eigener zentraler Eingang (NICHT K0)

## Verbindlicher Chatbefehl

`K:multi`

Nur EIN Befehl für Hab & Bewahr, Hobby Depot und Pferdeatelier. Die *angehängte originale WordPress-JSON* ist die einzige Quelle für die Portal- und Beitragszuordnung.

## Technischer Originalweg (bestehende Stationen, kein Neubau)

- Eigenes Repository: `hallo-netizen/k0-multiportal`
- Arbeitszweig: `k0-offline-rule-bindings-20261027`
- GitHub-Eingang: `.github/workflows/kmulti-portal-auto-intake.yml`
- Einziger Upload je Auftrag: eine **neue** unveränderte Datei unter `kmulti_inbox/<eindeutiger-name>.json`.
- Der GitHub-Push startet den vorhandenen Eingang; ein reiner Chatbefehl ohne Dateiübertragung nach GitHub löst **keinen** GitHub-Actions-Lauf aus. Die betreuende Chat-Instanz muss den tatsächlichen GitHub-Eingang auslösen, nicht nur den Befehl bestätigen.
- Der bestehende Eingang `kmulti_current_upload.select_current_upload` akzeptiert genau diese eine neue Datei. Kein Archiv, kein Test-Fallback, kein zweiter Auftrag.
- `kmulti_portal_entry.verify_source` prüft die Originaldatei **einmal** und übernimmt die Website aus `word_press_order_receipt.site_host`. Die bestehende `KMULTI_PORTAL_REGISTRY.json` liefert genau einen Portal- und Beitragsregelverweis; keine Neuwahl anhand Titel oder Dateiname:
  - `hab-und-bewahr.de` → `hab_und_bewahr`
  - `hobby-depot.de` → `hobby_depot`
  - `pferde-atelier.de` → `pferdeatelier`
- Alle fünf vorhandenen Auftragsfelder und alle ursprünglichen Artikelkennungen unverändert übergeben; beliebige positive Artikelanzahl.
- Gemeinsame bestehende Faktenrecherche → **erst nach echtem Forschungsbeleg** das portaleigene Beitragsregelbuch → bestehende Schreib-/Reparaturstrecke → vollständige nachgewiesene Fach- und Sprachprüfung (LanguageTool 6.8) → geprüfte, signierte Abschlussfreigabe → genau **eine** WordPress-Entwurfs-JSON im Chat. Keine parallele Fachentscheidung, kein nachgelagerter Zweitprüfer.
- Original-K0 niemals starten, beschreiben, verändern oder als Ersatz verwenden. Keine neuen WP-Plugins und keine automatischen Veröffentlichungen.

## Sichtbare Ausgabe — harte Grenze

Keine Erfolgsmeldung ohne **echten vollständig durchlaufenen** Original-K-Multi-Lauf und genau die verifizierte Entwurfsdatei mit Prüfnachweisen. Falls ein vorliegender Originalauftrag nicht vollständig bearbeitet werden kann, den konkret tatsächlich nachgewiesenen Blocker nennen; keine erfundene WordPress-Datei.

**Istzustand zum Einrichten dieses Startpunkts (24.11.2026):** Die echte zentrale Portal-Weiche unterstützt alle drei Portale. Vollständige Endfreigabe ist **noch nicht** belegt; `offline_rules/OFFLINE_RULE_BINDINGS.json` enthält `production_enabled=false`. Die Erstellung dieser Startdatei ist **keine** Freigabe des Writers und darf keine bestehenden Qualitäts- oder Signatur-Sperren aufheben.

`publish_allowed=false` — unverändert.
