# Hobbydepot: Stand Original-MINI-0.4.24.18 → ursprünglicher WordPress-K0-Eingang → K-Multi-Grenze

20.11.2026, ausschließlich Analyse/Offline-Abgleich – keine Produktionsänderung.

## Echtes Nutzerpaket technisch kontrolliert
- Quelle `texterstellung-k0-export-mit-zuordnung.json`, Vertrag `WP_K0_UPLOAD_PACKAGE_V1`, genau 3 Artikel.
- `k0_intake` ist exakt `PSERC_TEXTMACHINE_METADATA_BATCH_V2`, **alle fünf ursprünglichen Felder** `title, target_keyword, category, article_type, plan_slot`; Batch SHA256 vollständig nachgerechnet: `c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de`.
- `word_press_order_receipt.site_host=www.hobby-depot.de`, Unterpaket `next_textmachine_metadata_batch` entspricht `k0_intake` byteäquivalent als JSON-Objekt; Manifest SHA256 ist korrekt.
- Pro Artikel `metadata_binding` entspricht Original-Fünffelderzeile, `article_id` besitzt `article:24hex`-Form; `plan_slot` entspricht `SHA256('pserc-plan-slot-v2|'+ article_id)` für alle **3/3**. Alle drei K0-Beitragsarten sind `FAQ`.
- **Keine MINI-Wiederholung**: Die Original-Bogenschießen-K0-Aufträge sind bereits fertig an der K0-Grenze. Pferdeatelier-Original-0.4.39-Einmalimport wird ab Hobby-0.4.24.18 für zukünftige MINI-Chargen genutzt, ohne diese drei umzudeuten.
- K-Multi `offline_writer_dev/kmulti_common_research_entry.py` erwartet genau `k0_intake` und erzeugt eine neutral bleibende `WAITING_SHARED_RESEARCH`-Aufgabe. Der Umhüllungsvertrag `WP_K0_UPLOAD_PACKAGE_V1` wird vom vorhandenen K-Multi-Eingang **nicht** selbst angenommen. Die Portalidentität ist ausdrücklich im `word_press_order_receipt` enthalten; eine neue K-Multi-Technik für diese Bindung wird **nicht** als vorhanden behauptet.
- Nach aktueller K-Multi-Originalbindung `offline_rules/OFFLINE_RULE_BINDINGS.json` ist `hobby_depot=NO_VALUES_BLOCKED`, `production_enabled=false`. Fünf Hobby-Regelbuch-Kandidaten inklusive kompletter 121er-Quellen liegen nur unter `candidate_complete_books/`, **nicht** in der aktiven Produktionsbindung.
- Daher wäre ein Direktswitch auf K-Multi heute ein Vertragssprung. Erst **einen** portalneutralen Eintritt für die echte bisherige WP-Datei nachweisen, **eine** echte gemeinsame Faktenrecherche ausführen, **ein** genehmigtes eigenständiges Hobby-Fachregelbuch aufrufen, vollen eigenen Writer/LT6.8/QA und WordPress-Entwurf mit Positiv-/Negativfällen nachweisen. Keine zweite Kategorie-, Titel- oder Artikelartentscheidung.
- Produktionsfreigabe, zusätzliche DataForSEO-Abfragen, Writeraktivierung und WordPress-Änderungen bleiben aus.

## MINI-Änderung 20.11.2026
Hobbydepot-Plugin-Version 0.4.24.18 benutzt `miniSingleImport` **byteidentisch** zum Pferdeatelier Original 0.4.39. Nach lokalem externem Originalgate wird **ein** `MINI_SINGLE_FILE_REIMPORT_V1` als einzige WordPress-Rückgabedatei angenommen. Echte 20er Hobby-Originaldaten in WP-Mock: 20 abgeschlossen, 3 K0, 17 KLAERUNG, 0 doppelte. 92 Positiv-/Negativtests, 78 PHP-Lints, 87 ZIP CRC bestanden. Belege in Hobby Plugin-Büro und https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/20261120_HOBBY_042418_PFERDEATELIER_0439_SINGLE_IMPORT_VERIFIZIERT.md

Hinweis: Externe Original-Pferdeatelier-Freigabe nutzt eine **Integritätsprüfsumme** und keine digitale Signatur ihres Ausstellers; keine stärkere Echtheitsgarantie behaupten.
