# K-Multi / Hobbydepot – tatsächlicher Stand 28.11.2026

## 28.11.2026 – REALER GESAMTLAUF IM ORIGINALEN K-MULTI-EINGANG (aktueller Beleg)

**GitHub-Actions-Echtlauf:** [46129062575](https://github.com/hallo-netizen/k0-multiportal/actions/runs/46129062575), Originaleingang `.github/workflows/kmulti-portal-auto-intake.yml`, Originalauftrag als byte-identische Eingabekopie unter `kmulti_inbox/20261128-hobby-original-3faq-vollablauf-replay.json`, Commit `0125414c27b37d2a7ffd0adc73fe9953c8abf2da`.

- Gesamtworkflow tatsächlich beendet: GitHub Actions `conclusion=success` (Ausführung, **keine Inhaltsfreigabe**).
- Portalzuordnung **Hobbydepot**, 3 unveränderte Originalartikel; 3 aktuelle echte Manuskripte übernommen, keine neuen Artikel erzeugt.
- Vorliegende Quellenprüfung wiederverwendet, `semantic_research_approved=true`, neue Quellen-HTTP-Anfragen: **0**.
- Echtes LanguageTool 6.8 `PASS`; bestehender Hobby-Qualitätsbesitzer für die 3 Artikel **genau einmal** ausgeführt.
- Bestehender Reparatur-Rücklauf `RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS`; verantwortliche Ursprungsstelle `KMULTI_HOBBY_SOURCE_OWNER`. Die echte Abschlussausgabe wurde korrekt mit `ALL_121_RULES_NOT_RUN` blockiert.
- Aktuelle HTMLs hatten nach dem einzigen QA-Aufruf 11 offene Vor-WordPress-Nachweise pro Artikel; keine erdachten Freigaben, keine WordPress-Datei.
- Erfolgreiche GitHub-Ausführung bedeutet **nicht**, dass das System selbständig alle offenen Inhalts-/Quellennachweise repariert. Die finale **automatische** Reparatur und Freigabe ist unter den unveränderten Originalzuständigkeiten weiterhin nicht abgeschlossen.
- K0-Runtime, Hab-Workflow, Originalregelwerke und WordPress-Ausgabesperre **nicht geändert**.

**Artefakt:** [Original-Eingang, echte QA und Reparaturrückgabe](https://github.com/hallo-netizen/k0-multiportal/actions/runs/46129062575/artifacts/15257206665).

---


**Einzige operative Wahrheit:** [Original-K-Multi-Run 46128229955](https://github.com/hallo-netizen/k0-multiportal/actions/runs/46128229955), Branch `k0-offline-rule-bindings-20261027`, Commit `de16660fc7873c2888cd035c3ec3264ed9972274`.

## Heute wirklich durchgeführt
- Die bestehende K-Multi-LanguageTool-6.8-Action verarbeitet nun die **aktuellen** drei Autorenmanuskripte aus `kmulti_author_drafts/c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de.json`, nicht mehr die eingefrorene Testfassung. Der reale Sprachprüfer meldet PASS für 3/3.
- In derselben bereits bestehenden Action wurde die schon vorhandene Funktion `run_existing_hobby_quality_owner` einmal auf die drei Originalartikel, das unveränderte 121-Regel-Katalogpaket, die bestehenden Hobby-FAQ-Regeln, die aktuelle freigegebene Quellenprüfung und den **frischen** echten LanguageTool-Beleg angewendet.
- Der ebenfalls schon vorhandene `handoff_existing_hobby_qa_repairs` lieferte `RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS`, nächster Verantwortlicher `KMULTI_HOBBY_SOURCE_OWNER`.
- Der GitHub-Run wurde mit `conclusion: success` abgeschlossen; das ist **der Erfolg der Ausführung**, **nicht** eine bestandene Inhaltsfreigabe.
- Der originale K0-Lauf wurde **nicht** aufgerufen oder verändert. Keine WordPress-Datei erzeugt.

## Echte verbleibende Vor-WordPress-Fehler **je** Originalartikel (11)
`links.required_roles`, `links.bound_pairs_exact`, `links.registry_active`, `links.section_placement`, `links.relative_internal_only`, `links.distributed_across_blocks`, `links.runtime_roles_bound`, `baseline.external_gate_hash_binding`, `integrity.content_validator_contract_supported`, `integrity.wave2_contract`, `integrity.link_registry_hash`.

Damit sind 7 Linkregeln und 4 weitere Originalprüfer-/Integritätsbelege noch offen; 7 echte WordPress-Renderprüfungen sind separat bis nach einem tatsächlichen Import zurückgestellt.

### Ursachen, ohne Raten oder Scheinfreigaben
- Die aktuellen drei Artikel enthalten jeweils drei **externe** Fachquellenlinks, aber keine durch WordPress bestätigten **internen** Links mit den drei vorgeschriebenen Rollen. In `kmulti_source_semantic_reviews/<batch>.json` fehlt `original_wp_link_registry`. Kategorienamen oder Website-Host allein beweisen keine Linkziele. Keine künstlichen Ziel-URLs einsetzen.
- Die Quelle `kmulti_source_semantic_reviews/<batch>.json` enthält bereits `actual_full_fact_pack_approved: true`, alle 3 Quellen- und Autorenhashes passen. **Diese Quelle nicht erneut als ungeprüft behandeln.**
- Die unabhängigen Original-PPM-Abschlussnachweise (`original_ppm679_actual_engine_receipt`) sind für die Artikel nicht vorhanden; dadurch bleiben Baseline und Integritätsprüfungen FAIL. Nicht mit erfundenen PASS-Berichten ersetzen; keine Original-K0-Module in K-Multi importieren.

## Dauerhafte reale Belege
- [GitHub-Lauf / reale LanguageTool- und QA-Schritte](https://github.com/hallo-netizen/k0-multiportal/actions/runs/46128229955)
- [Artefakt: echte Native-Quality-Prüfung und Reparaturübergabe](https://github.com/hallo-netizen/k0-multiportal/actions/runs/46128229955/artifacts/15256169169)
- [Artefakt: reale LanguageTool-Ergebnisse](https://github.com/hallo-netizen/k0-multiportal/actions/runs/46128229955/artifacts/15257130441)

**Nächster konkreter Arbeitsschritt:** Im **originalen Hobbydepot-Quellenverantwortlichen** den nachweislich aktiven WordPress-Linkbestand für die drei Linkrollen authentisch beschaffen und die sieben Linkregeln am selben Artikelpaket reparieren; in der **originalen Prüfstelle** echte PPM-/Integritätsbelege für genau die aktuellen HTMLs nachreichen. Danach denselben vorhandenen Einmallauf fortsetzen. Die Schutzsperre für WordPress bleibt bis zu echten PASS-Ergebnissen aktiv.
