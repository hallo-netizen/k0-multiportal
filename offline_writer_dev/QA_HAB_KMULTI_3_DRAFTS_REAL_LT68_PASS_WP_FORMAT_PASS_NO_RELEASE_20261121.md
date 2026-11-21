# Hab & Bewahr – K-Multi Originalworkflow: 3 echte Aufträge, Stand 21.11.2026

## 1. Originaleingang
- Unveränderter Originalauftrag: `kmulti_inbox/20261121-hab-3-current-original-upload-1940.json`, `source_batch_sha256=1f3d002295c0dfe9d82e2fb686b8403a4ff0d48ac6ab29d9bfedaeeceea3376c`.
- Original K-Multi Auto-Portal-Eingang `hab_und_bewahr`, Originaltypen Beratung/Vergleich/Beratung, ursprüngliche fünf Felder unverändert, keine alte K0-Ausführung.

## 2. Tatsächlich belegte Originalstationen
- Gemeinsame Quellenstation: GitHub https://github.com/hallo-netizen/k0-multiportal/actions/runs/44944107333, **5 amtliche Originalseiten tatsächlich abgerufen, 12 echte wörtliche Textbelege gefunden**, drei Originalaufträge. Der Quellenbeleg bescheinigt KEINE vollständige inhaltliche Quellenfreigabe.
- Drei substantielle echte Autorenentwürfe, im Original-K-Multi-Projekt abgelegt: `offline_writer_dev/portal_auto/hab_current/hab_3_original_authored_drafts_NOT_RELEASED.json`. Sie sind ausdrücklich manuell verfasste Modell-Entwürfe, nicht durch einen nachweislich produktiv autonomen K-Multi-Autor erzeugt.
- Bestehende K-Multi-Autorenstation prüft Originalidentität, die Pflichtlisten je Artikeltyp, Überschriften/Abschnittsstruktur, drei feste Links inklusive „Weiterführende Informationen“, Mindestanteil der Schlussabschnitte, Tabellen und echte 4 Quellemarker je Artikel. 25 Positiv-/Negativtests lokal bestanden.
- Echte LanguageTool-6.8-Prüfung, originales pinntes Tool (JAR SHA-256 `2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8`) auf den *nach der Strukturkorrektur endgültig vorliegenden drei Entwürfen*: **PASS, 0/0/0 ungelöste Sprachfehler**. GitHub https://github.com/hallo-netizen/k0-multiportal/actions/runs/44945946991; insgesamt **223 technische Tests** (57+88+25+53) bestanden. Diese sind KEINE 110 vollständigen Hab-Inhaltsprüfungen.
- Echter Original-WordPress-Importer aus bestehendem Hab-Plugin 0.4.31.20 (`PSERC_System4_Import::normalizePayload`) mit aktuellen 3 Artikeltexten lokal als reiner Formatcheck ausgeführt: **3/3 Payloads normalisiert**. Veränderte Plan-Slot-Identität blockiert mit `PSERC_SYSTEM4_CANONICAL_PLAN_SLOT_MISMATCH`. Kein WordPress-Schreibvorgang.

## 3. Verbleibende nachgewiesene Sperren – keine falsche Freigabe
- Original Quellen-Owner hat bisher nur eindeutige echte Quelle-/Auszugtreffer bescheinigt. Vollständige fachliche/semantische Faktenfreigabe **nicht erstellt**, `semantic_fact_approval=false`.
- **Alle 110 HARD-Regeln** der Hab-Fachregelbücher und finales echtes unabhängiges WP-Rendering/Integritätsgate **nicht vollständig umgesetzt/durchlaufen**. Prüfstatus `full_hab_110_hard_rules_verified=false` bleibt gültig.
- Finale eigenständige signierte K-Multi-Release-Autorität nicht freigegeben; bestehender Hab-Writer-Release-Gate blockiert. Die original K-Multi-Quellen/HTML-Entwürfe haben daher `publish_allowed=false` und sind KEIN verifiziertes WordPress-Reimportpaket.
- Vorher erstellte lokale Vorschau mit `PFERDE_ATELIER_WORDPRESS_IMPORT_V1` ist nur für den tatsächlich unveränderten WordPress-Importer-Normalisierungstest benutzt worden. **Sie darf nicht als echtes K-Multi-Importpaket ausgeliefert oder importiert werden.**

## 4. Verbindlicher nächster Arbeitsblock
Im bestehenden K-Multi die finale semantische Faktentrace-Freigabe und die fehlenden realen HARD-Regelprüfer korrekt an Original-Owner anschließen, negativen Freigabetest erhalten und erst dann den echten signierten WordPress-Draft-Transport ausgeben. Keine kostenpflichtige Keywordrecherche und kein alter K0.
