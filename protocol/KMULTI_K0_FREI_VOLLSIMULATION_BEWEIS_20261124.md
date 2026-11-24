# K-Multi: Beweisstand 24.11.2026 — kein ausgeführter oder kopierter K0-Code

## Auftrag und unveränderte Originalquelle

- Echter WordPress-Auftrag: `kmulti_inbox/20261124-hab-kameras-drei-aktuelle-wordpress-datei.json`
- Ermitteltes Portal: `hab_und_bewahr`; drei unverändert zugeordnete Beiträge: `HAB_VERGLEICH`, `HAB_RATGEBER`, `HAB_RATGEBER`
- Quell-Auftragsprüfsumme: `7447dbb66cdf6634e71df9d135d3fef4b1c54770b8306deb576e41859decd024`
- Eingangsprotokoll: https://github.com/hallo-netizen/k0-multiportal/actions/runs/45423640224

## Tatsächlich reparierte Kopplungsfehler

1. `.github/workflows/kmulti-portal-auto-intake.yml`: ausführenden Aufruf `offline_writer_dev.original_engine_verified.engine.k0_wp_upload.write_runs` entfernt. K-Multi verwendet seinen bereits vorhandenen eigenen `kmulti_portal_entry.verify_source` und `build_worker_handoff`. Keine Kopie von K0-Code.
2. `.github/workflows/kmulti-hobby-five-types.yml`: direkte Einbindung von `k0_wp_upload.unpack` und `k0_full_rules.writer_rule_bundle` entfernt; bestehende unabhängige K-Multi-Routing- und Katalogprüfung übernimmt diese Stelle.
3. `offline_writer_dev/portal_auto/test_kmulti_universal_start.py`: unmittelbare Test-Imports der K0-Komponenten entfernt.
4. `offline_writer_dev/hobby_rule_profile_preflight.py`: vormals aktive Durchsuchung von K0-Python-Dateien deaktiviert; Fachregelverweise kommen aus dem K-Multi-Katalog, der Vollqualitäts-PASS bleibt gesperrt.
5. `offline_writer_dev/kmulti_authoring_station.py`: wiederholtes Prüfen und Korrigieren beim **gleichen K-Multi-Autor** angebunden. Originalkennung/WordPress-Felder sind dabei unveränderlich. Ein Fehler in der Artikelkennung wird nicht stillschweigend vom Textautor überschrieben.
6. `offline_writer_dev/portal_auto/test_kmulti_no_k0_runtime.py`: eigener Regressionstest prüft alle sechs aktiven Workflows sowie die K-Multi-Python-Imports auf K0-Ausführung.

**Nicht angefasst:** Original-K0-Repository, dessen Writer und originale Quality Owner. Das historische Verzeichnis `offline_writer_dev/original_engine_verified` bleibt als archivierter Altbestand auf der Platte, ist aber aus den aktiven K-Multi-Workflows vollständig ausgeklinkt.

## Echte GitHub-Beweise

- Vollstrecken-Simulation 24.11.: https://github.com/hallo-netizen/k0-multiportal/actions/runs/45426297253 — **SUCCESS**
- 29 native Portal-/Sicherheit-/K0-Isolations-Tests: PASS.
- 50 Hab-Autor-/Reparatur-/Textstruktur-Tests: PASS. Mit bestehenden Hab-Originalentwürfen wurde ein fehlerhafter Artikel an denselben Autor zurückgereicht, durch einen bereits vorliegenden korrigierten Entwurf ersetzt und erneut vom **bestehenden** Prüfer akzeptiert. **Nicht** die automatische Erzeugung neuer Artikel durch einen tatsächlichen Writer.
- Original Hab 3er-Eingang, echte Stationsinventur: PASS als Diagnose, komplette Freigabe **NEIN**.
- 10 Hobby-Vollstrecken-Transport-Tests: PASS. Es wurde das bisherige signierte finale Transportverfahren auch unter **künstlich positiven Qualitätsbelegen** in einem vergänglichen Testverzeichnis geprüft. Die künstliche Ausgabedatei wurde gelöscht; das ist **kein** echter Qualitätspass und keine finale WordPress-Datei.
- Neuer echter Hab-Kamera-Auftrag 24.11.: Portal, Artikeltypen, Datenübergabe und gemeinsamer Rechercheauftrag PASS. Quellenrecherche, Writer, vollumfängliche Prüfung und finale Dateiausgabe **noch nicht ausgeführt**.

Drei GitHub-Aktionsdateien zur Diagnose im erfolgreichen Run (als Artifact):
`KMULTI_HAB_FULLCHAIN_REAL_STAGE_AUDIT_NOT_IMPORT.json`,
`KMULTI_HOBBY_FULL_CHAIN_SIMULATION_NOT_IMPORT.json`,
`KMULTI_K0_FREI_GESAMTSIMULATION_MIT_BELEG_NICHT_IMPORT.json`.

## Grenzen — keine Scheinfreigabe

- **89 bestandene Tests und ein auditierter Hab-Vorgang** sind ein nachgewiesener *Simulations-/Sicherheitstest*, **kein** erfolgreicher echter mehrstufiger Artikelproduktionslauf.
- Der echte K-Multi-Schreiber für neue Hab-/Hobby-/Pferde-Aufträge, der originale semantische Faktenabschluss, der vollständige Regelcheck, die echte LanguageTool-Prüfung des **aktuellen** Auftrags sowie die vertrauenswürdige Produktionssignatur sind noch nicht zum vollständigen realen Lauf verbunden.
- Freigabe: `production_enabled=false`, `publish_allowed=false`. Kein stiller Ersatz durch K0 oder fiktive Pass-Berichte.
- Die vereinbarte allgemeine Reparaturschleife braucht den tatsächlich ausführbaren jeweiligen Schreiber als Rückruf. Der bestehende Hab-Autorreparaturtest beweist den Rücklauf mit vorhandenem korrigiertem Entwurf, nicht einen neuen automatischen KI-Writervorgang.

**Nächster sachlicher Umsetzungsschritt:** Bereits vorhandenen K-Multi-Recherche-Owner an den aktuellen Auftrag binden, dessen echte Belege ausführen, dann den eigenständigen K-Multi-Schreiber in die Autor-Reparaturschleife einhängen und erst danach die vorhandenen Fach-/Sprach-/Freigabeprüfer mit echten aktuellen Artikeltexten durchlaufen lassen. Keine neue Entscheidung, kein K0-Copy.
