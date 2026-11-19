# K-Multi – Hab-&-Bewahr-Anbindung: zentraler Übergabestand (19.11.2026)

**Stand:** Fünf getrennte, inhaltsgleiche Regelbücher liegen lokal im K-Multi-Entwicklungsbüro (`rulebooks/`). Die Zuordnung `BINDING_MANIFEST.json` und der eigenständige `offline_rule_selector.py` ermöglichen eine **offline prüfbare** Auswahl anhand bereits festgestelltem Portal + Beitragsart. Noch **KEINE** technische Aufrufstelle im Schreibworkflow und **KEINE** produktive Freigabe.

**Aufteilung:** Die eigentlichen Textregeln werden ausschließlich im Hab-Büro fachlich gepflegt; K-Multi hält für einen reproduzierbaren Lauf geprüfte Kopien mit exaktem Versionsnachweis. Kein Fallback auf Pferdeatelier-Regeln.

**Getrennte fünf Hab-Typen:** FAQ, Ratgeber & Wissen, Vergleich, Anleitung & Checkliste, Bericht & Praxisfall. In den gespeicherten Entwürfen: die bisherigen allgemeinen Regeln einschließlich 750–900 Wörtern; die Hab-Besonderheiten sind teils noch zur fachlichen Zustimmung offen.

**Bereits vereinbarte freiwillige amtliche Informationslinks:** ausschließlich echte staatliche Einrichtungen, falls für das Thema sinnvoll, grundsätzlich am Artikelende/Fußnote, Startseite oder Hauptkategorie zulässig, `rel="nofollow"` verpflichtend; keine Pflichtlinks. **Technische Anwendung ist noch nicht aktiv**, keine unzulässigen Behelfswege.

**Was jetzt tatsächlich erledigt ist:** fünf identische Kopien; zentrale Zuordnungsdaten; isolierter Auswahlcode mit Schutz gegen fremdes Portal, unbekannten Typ, geänderte Datei und verfrühte Writer-Nutzung. Bestehende `OFFLINE_RULE_BINDINGS.json`, Writer, Plugins, WordPress, Quarantäne und GitHub Workflows **nicht geändert**.

**Was noch fehlt:** Fachliche Freigabe der Hab-Sonderregeln und drei Typabgrenzungen; saubere Anbindung dieser isolierten Auswahlstelle in den *neuen* Workflow; originale Writer-/Sprach-/WordPress-Entwurfs-Prüfung. Der hier geprüfte K-Multi-Zweig hat hierfür noch keinen vollständig ausführbaren Schreibweg. Eine Zuordnungsdatei allein ist kein fertiger End-to-End-Workflow.

**Für neuen Chat:** Im K-Multi-Repository `hallo-netizen/k0-multiportal` auf Zweig `k0-offline-rule-bindings-20261027` nur diesen Ordner öffnen. **Nächster Schritt:** ohne Umbau des gesamten Ablaufs den exakten neuen Writer-Einsprung finden und diese eine Auswahlstelle anschließen, danach positive und negative End-to-End-Tests. Bis dahin NO-GO.
