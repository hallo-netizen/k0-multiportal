# K0 Multiportal: zentraler Regelkatalog im Offline-Entwicklungsbranch

**Nicht produktiv. Kein Publizieren, keine externen Schnittstellen und kein Fallback.**

- `shared/RULE_CATALOG.json` ist ein bytegenauer Originalkatalog mit **121 Regeln, davon 114 HARD**.
- `pferdeatelier/RULE_VALUES.json` ist die bytegenaue ursprüngliche Wertetabelle **nur für Pferdeatelier**; ausdrücklich noch nicht zum produktiven Einsatz freigegeben.
- `OFFLINE_RULE_BINDINGS.json` bindet die beiden Dateien an die Original-Prüfsummen und blockiert jede Veröffentlichung.
- Für `hobby_depot` und `hab_und_bewahr` bestehen **keine freigegebenen eigenen Wertetabellen**. Die Anwendung hat dann zu stoppen, niemals Pferdeatelier-Regeln als Ersatz zu verwenden.
- `RULE_DATA_AUDIT_20261027.json` hält den durchgeführten Vergleich mit den originalen Regeln fest (20 von 20 Datenprüfungen bestanden).

Dieser Branch enthält keine GitHub Actions. Ein erfolgreiches Daten-Audit ist **keine** bestandene K0-Produktionskette. Die eigentliche Einbindung in die vollständige Schreibstation, die PPM/PSERC-Zuordnung und jede WordPress-Anbindung bleiben gesperrt.
