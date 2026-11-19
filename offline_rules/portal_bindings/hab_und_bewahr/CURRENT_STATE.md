# AKTUELLER STAND – HAB-FUENFFELD-UEBERGABE NACHGEWIESEN (19.11.2026)

**Erledigt:** Echtes unverändertes Hab-Plugin `0.4.31.6` erneut lokal geladen und dessen Original-Übergabe-/Rückgabe-Prüfungen **31/31 bestanden**. Einen aus Original-PHP erzeugten Fünffelder-Export ausschließlich **offline** mit den getrennten Hab-Regelbüchern verbunden: Beratung → Ratgeber/Wissen, FAQ → FAQ, Vergleich → Vergleich, Anleitung/Pflege → Anleitung & Checkliste (die ursprünglichen Typnamen bleiben unverändert). **8/8** positive/negative lokale Bridge-Tests; keine zusätzlichen Exportfelder und kein Workflowumbau.

**Noch nicht möglich:** Die fünfte Hab-Fachart „Bericht & Praxisfall“ ist im jetzigen Plugin **nicht auswählbar**; keine erfundene Ersatzzuordnung. Die 285 Kategorien sind historischer Testbestand, kein aktueller WordPress-Beweis. Der neue K-Multi-Komplettschreiber liegt in dieser Ablage weiterhin **nicht** ausführbar vor. `writer_ready=false`, `production_enabled=false`, keine WordPress-Schreibaktion.

**Einzige neue technische Stelle:** `hab_five_field_bridge.py` neben dem bestehenden `offline_rule_selector.py`. Es ist keine zusätzliche Beitragsart-Entscheidung, sondern die feste Übersetzung der einmal im Plugin gewählten fünf Typnamen in das eine zuständige Hab-Regelbuch. Keine Fremdportal-Fallbacks.

**Echte Quellen/Testnachweise:** `QA_HAB_04316_TO_KMULTI_OFFLINE_20261119.json`, `test_hab_five_field_bridge.py`, `HAB_04316_ORIGINAL_PHP_FIVE_FIELD_BATCH_TEST_FIXTURE.json` und `HAB_285_HISTORICAL_CATEGORIES_OFFLINE_ONLY.json`.

**Nächster Schritt:** Nur wenn der neue K-Multi-Writereingang tatsächlich vorliegt, an diese eine Stelle anschließen und echte Artikel inklusive Sprachprüfung/WordPress-Entwurf testen. Der alte Produktionsweg, die WordPress-Plugins und die anderen Portalregeln bleiben unberührt.

---

# 19.11.2026 – AKTUELLER HAB-FACHREGELSTAND IN K-MULTI NACHGEFÜHRT

**Fachlich freigegeben:** Alle fünf Hab-Regelbücher sind mit den fünf aktuellen Hab-Büro-Dateien exakt synchronisiert. Pro Datei genau eine genehmigte Artikelausrichtung und zwei verbindliche Hab-Grundregeln (Sicherheits-/Sachlichkeitsregel, freiwilliger staatlicher Informationslink am Ende mit `nofollow` nur bei Mehrwert). Alte formale Textregeln einschließlich 750–900 Wörter bleiben erhalten.

**Technik:** `offline_rule_selector.py` wählt offline genau eines der fünf Bücher; fremde Portale und unbekannte Typen gesperrt. `writer_ready=false` und unveränderte globale OFFLINE-Regeln. **Weder richtiger neuer Schreibablauf noch Sprachprüfung oder WordPress-Import damit vollständig getestet.** Kein Produktions-GO.

**Nachweise:** `QA_FACHREGELN_SYNC_20261119.json`; lokale Regelbuchdateien im Ordner `rulebooks/`. Aktualisierte Zuordnung: `BINDING_MANIFEST.json`, archivierter Quellweg `SOURCE_MAP_ONLY_20261119.json`.

**Weiter in jedem Chat:** Neuer Workflow nutzt zentral die bestehende Auswahlstelle, keine Eigenregeln eines anderen Portals. Für die optionalen amtlichen Links darf erst nach echtem Writer-Test eine eng begrenzte Hab-spezifische Ausgabeunterstützung aktiviert werden; sonst unverändert.

---
# NACHPRÜFUNG 19.11.2026 – ISOLIERTE HAB-REGELWAHL ERSTELLT

**Status für Folgechats:** Fünf eigenständige Hab-Beitragsregelbücher sind im K-Multi-Büro als **unveränderte lokale Kopien** abgelegt. Die eigene, unabhängig nutzbare Auswahl `offline_rule_selector.py` bindet exakt **Portal + Beitragsart** und sperrt fremde Portale, unbekannte Typen, manipulierte Quellen und die vorzeitige Übergabe an einen Writer. **Noch kein Aufruf aus einem echten neuen Schreibworkflow!** `OFFLINE_RULE_BINDINGS.json` weiterhin bewusst NO_VALUES_BLOCKED.

**Technisch geprüft:** 5 positive und 4 negative isolierte Auswahltests an synthetischen Testdaten PASS; zusätzlich 5/5 tatsächlich im GitHub-Büro gespeicherte Fachregelkopien mit unveränderten Git-Dateiprüfsummen PASS. Keine alte Datei außerhalb dieses Ordners, kein Plugin, kein WordPress und keine Textregel verändert. **Prüfbeleg:** `QA_OFFLINE_BINDING_20261119.json`.

**Fachlicher Status:** Fünf Beitragsarten existieren, aber einzelne Hab-spezifische Regeln und drei Typabgrenzungen sind noch fachlich offen. Freiwillige, ausschließlich staatliche Fußnotenlinks mit `nofollow` sind besprochen, im Writer noch nicht aktiv. Originaltextlänge 750–900 Wörter bleibt unverändert.

**Nächste Arbeit in beliebigem Chat:** Das echte Einsprungmodul des *neuen* K-Multi-Writers identifizieren und nur dort den einen vorhandenen Regelwähler anschließen; keine neue Textentscheidung, keine neuen Prüfstationen, kein Umbau des übrigen Workflows. Dann End-to-End-Artikelauftrag und Test-WordPress-Entwurf mit echten Prüfnachweisen. Erst danach Aktivierung.

---

# K-Multi – Hab-&-Bewahr-Anbindung: zentraler Übergabestand (19.11.2026)

**Stand:** Fünf getrennte, inhaltsgleiche Regelbücher liegen lokal im K-Multi-Entwicklungsbüro (`rulebooks/`). Die Zuordnung `BINDING_MANIFEST.json` und der eigenständige `offline_rule_selector.py` ermöglichen eine **offline prüfbare** Auswahl anhand bereits festgestelltem Portal + Beitragsart. Noch **KEINE** technische Aufrufstelle im Schreibworkflow und **KEINE** produktive Freigabe.

**Aufteilung:** Die eigentlichen Textregeln werden ausschließlich im Hab-Büro fachlich gepflegt; K-Multi hält für einen reproduzierbaren Lauf geprüfte Kopien mit exaktem Versionsnachweis. Kein Fallback auf Pferdeatelier-Regeln.

**Getrennte fünf Hab-Typen:** FAQ, Ratgeber & Wissen, Vergleich, Anleitung & Checkliste, Bericht & Praxisfall. In den gespeicherten Entwürfen: die bisherigen allgemeinen Regeln einschließlich 750–900 Wörtern; die Hab-Besonderheiten sind teils noch zur fachlichen Zustimmung offen.

**Bereits vereinbarte freiwillige amtliche Informationslinks:** ausschließlich echte staatliche Einrichtungen, falls für das Thema sinnvoll, grundsätzlich am Artikelende/Fußnote, Startseite oder Hauptkategorie zulässig, `rel="nofollow"` verpflichtend; keine Pflichtlinks. **Technische Anwendung ist noch nicht aktiv**, keine unzulässigen Behelfswege.

**Was jetzt tatsächlich erledigt ist:** fünf identische Kopien; zentrale Zuordnungsdaten; isolierter Auswahlcode mit Schutz gegen fremdes Portal, unbekannten Typ, geänderte Datei und verfrühte Writer-Nutzung. Bestehende `OFFLINE_RULE_BINDINGS.json`, Writer, Plugins, WordPress, Quarantäne und GitHub Workflows **nicht geändert**.

**Was noch fehlt:** Fachliche Freigabe der Hab-Sonderregeln und drei Typabgrenzungen; saubere Anbindung dieser isolierten Auswahlstelle in den *neuen* Workflow; originale Writer-/Sprach-/WordPress-Entwurfs-Prüfung. Der hier geprüfte K-Multi-Zweig hat hierfür noch keinen vollständig ausführbaren Schreibweg. Eine Zuordnungsdatei allein ist kein fertiger End-to-End-Workflow.

**Für neuen Chat:** Im K-Multi-Repository `hallo-netizen/k0-multiportal` auf Zweig `k0-offline-rule-bindings-20261027` nur diesen Ordner öffnen. **Nächster Schritt:** ohne Umbau des gesamten Ablaufs den exakten neuen Writer-Einsprung finden und diese eine Auswahlstelle anschließen, danach positive und negative End-to-End-Tests. Bis dahin NO-GO.
