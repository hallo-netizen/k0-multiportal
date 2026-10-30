# K0 Multiportal: zentraler Regelbestand – Offline-Entwicklung

**KEINE PRODUKTION. KEIN WORDPRESS. KEINE GITHUB-ACTIONS. KEIN FALLBACK.**

## Geprüfte Originaldaten (Branch nur zur Entwicklung)

1. `shared/RULE_CATALOG.json`: 121 Regeln, 114 HARD insgesamt, davon 85 HARD für Artikel.
2. `pferdeatelier/RULE_VALUES.json`: Originalregelwerte für Pferdeatelier, mit 4 Original-Beitragsarten: Beratung, FAQ, Pflege, Vergleich.
3. `shared/FIELD_POLICY.json`: Original-Feldvorgaben.
4. `shared/TEXTMACHINE_SCOPE_REFERENCE.json`: Originalvorgaben zur **einen zentralen Prüfung**; keine doppelte Prüfung bereits bestandener Artikelregeln.

Diese vier Dateien wurden am 30.10.2026 unverändert mit ihren ursprünglichen Git-Blob-Prüfsummen verglichen. Die externe Datenprüfung beweist noch keinen vollständigen K0-Schreibprozess.

`OFFLINE_RULE_BINDINGS.json` sperrt weiterhin alle Portale, Veröffentlichungen und produktiven Schnittstellen. Hobby Depot und Hab & Bewahr haben keine eigenen genehmigten Wertetabellen; **Pferdeatelier-Regeln sind kein Ersatz**.

## Lokal geprüfter Übergang (V8)

In der Offline-Werkbank ist `scripts/audit_rule_bindings.py` die **eine zentrale Regelprüfstelle**. Sie bindet alle vier unveränderten Quelldateien anhand ihrer Original-Prüfsummen. Unbekannte Beitragsarten, fehlende Quellen und fremde Portale werden blockiert. Dies ist eine Referenz-Regelbindung, **keine Schreib- oder Produktionsfreigabe**.

Der unabhängige Artikel-/WordPress-Gesamtdurchlauf, die alten isolierten PPM-/PSERC-Pakete und die eigenen Fachregelwerte für Hobby Depot und Hab & Bewahr bleiben offen.

**Status: Offline-Datenprüfung PASS; Produktionsfreigabe NO-GO.**
