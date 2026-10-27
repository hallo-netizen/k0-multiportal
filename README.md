# K0 Multiportal — abgeschottete Entwicklungsablage

**Status: QUARANTÄNE / KEINE PRODUKTION / KEINE AUSFÜHRUNG.**

Dieses private Repository ist eine eigenständige, nicht produktive Arbeitskopie. Es enthält derzeit **keinen ausführbaren K0-Produktionsweg** und keine Verbindung zu WordPress.

## Referenzbestand
- `quarantine/k0_sources/`: 33 Dateien aus dem festgehaltenen K0-Quellstand, jeweils als nicht ausführbare `.source`-Datei.
- `quarantine/k0_dependencies/`: 5 textbasierte Referenznachweise, ebenfalls `.source`.
- `quarantine/COPY_INTEGRITY_20261027.json.source`: archiviertes Prüfergebnis zum bytegenauen Vergleich.

Quellstand für die Referenzprüfung: `cefe63b644d7b365dc61fccd76d6adc245de0fd1`.

## Sicherheitsgrenzen
- Keine GitHub Actions und keine alten Git-Remotes.
- Keine Zugangsdaten oder externen WP-Ziele.
- Keine produktiven Archivpakete (insbesondere keine alten PPM/PSERC-ZIP-Dateien).
- Keine Übernahme historischer Artikelläufe aus `real_runs/`.
- Referenzquellen aus `quarantine/` **niemals direkt ausführen**.
- Es gibt keinen zulässigen Fallback auf Pferdeatelier-Ziele oder Original-Zugänge.
- Ein bestandener Quellenvergleich ist keine Freigabe für Artikelerstellung oder WordPress-Import.

## Nächste Freigabegates
Zuerst die ausführbare Kopie unabhängig und ohne Netz-/Produktionszugang erstellen, dann portalgetrennte Artikelarten und Regeln mit Positiv- und Negativtests über die gesamte K0-Kette prüfen. Erst anschließend können gesondert geprüfte, portalgebundene Anschlüsse erwogen werden.

**Publish erlaubt: nein. Original-K0 bleibt unverändert.**
