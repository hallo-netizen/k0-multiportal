# K-Multi – Hobbydepot: drei echte FAQ-Aufträge, erste eigenständige Schreibprobe

**Entwicklung/Test, 20.11.2026. Kein alter K0-Start und keine Änderung am K0-Repository.**

Dieser neue K-Multi-Testzweig nimmt die vom Hobbydepot-WordPress-Regal **bereits verbindlich festgelegten drei Artikelaufträge** an. Nur die unveränderten fünf Felder und der ursprüngliche WordPress-Receipt sind zulässig; der Portalname wird aus `site_host=www.hobby-depot.de` gelesen. Die vorhandenen drei Artikelarten sind `FAQ`. Andere, noch nicht eingerichtete Typen werden nicht heimlich als FAQ neu entschieden.

## Was hier wirklich ausgeführt wird

- `kmulti_hobby_bridge.py prepare`: überprüft die aktuelle Originaldatei `WP_K0_UPLOAD_PACKAGE_V1` inklusive Batch-/Manifestprüfsumme, drei Artikel-IDs, Kategorien, Titel, Artikeltyp und Planplätzen. Ergebnis: genau drei reine K-Multi-Recherche-/Schreibaufträge, kein alter K0-Aufruf.
- **Eigenständiges Hobby-FAQ-Regelbuch:** Mit `--rulebook` wird die wirkliche neue K-Multi-Hobby-Regelbuchdatei geladen und auf Portal, FAQ-Typ und vollständigen Originalquellenkatalog (121 Regeln, 114 HARD) geprüft; die Schreibfreigabe bleibt absichtlich gesperrt.
- Die drei Texte in `fixtures/kmulti_hobby_3_authored_faq.json` wurden als **konkrete Chat-Autorenprobe** anhand der Hobby-FAQ-Vorgaben und recherchierter Quellen erstellt. Sie sind NICHT das Ergebnis eines autonomen produktiven K-Multi-Writers.
- `kmulti_hobby_bridge.py preview`: eine einzige technische Quellen-/Identitäts-/Artikelstrukturprüfung ohne erneute Fachentscheidungen. Texte/Beleg-URLs werden nicht als vollständig bestätigte Recherche oder LanguageTool-6.8-Ergebnisse ausgegeben. Aktuelles Resultat: drei vollständige Textentwürfe, technisch konsistente K-Multi-Vorschau, **keine** produktive Importfreigabe.
- Original-WordPress-Importer `PSERC_System4_Import::normalizePayload` aus der unveränderten Hobbydepot-Plugin-ZIP 0.4.24.18 wurde separat offline mit dem dreiteiligen Entwurfsformat aufgerufen: `PSERC_SYSTEM4_PAYLOAD_VALID`, 3 Artikel, `publish_allowed=false`. Das prüft **nur das Transportformat**, nicht den fertigen K-Multi-Text und keine Live-WordPress-Installation.

## Entwickler-Test direkt im bestehenden K-Multi-Repository

```bash
cd offline_writer_dev/hobby_trial
python -m unittest -v test_kmulti_hobby_bridge.py
python kmulti_hobby_bridge.py prepare fixtures/original_wordpress_hobby_3.json \
  --rulebook ../../offline_rules/portal_bindings/hobby_depot/proposals_20261120/candidate_complete_books/20_FAQ_FULL_SOURCE_CANDIDATE.json \
  --output KMULTI_HOBBY_3_FAQ_TESTAUFTRAEGE.json
python kmulti_hobby_bridge.py preview fixtures/original_wordpress_hobby_3.json \
  fixtures/kmulti_hobby_3_authored_faq.json \
  --rulebook ../../offline_rules/portal_bindings/hobby_depot/proposals_20261120/candidate_complete_books/20_FAQ_FULL_SOURCE_CANDIDATE.json \
  --output KMULTI_HOBBY_3_FAQ_PREVIEW.json
```

## Echter Produktionsblocker – offen und konkret

Eine eigenständige ausführbare K-Multi-Autorenschaft mit **echtem vollständigem Quellen-Faktenbeleg**, einer vollständigen **121-Regel-Inhaltsprüfung**, **LanguageTool 6.8**, technischer Einzel-Verantwortung und endgültiger WordPress-Entwurfsfreigabe fehlt weiterhin. Das Einlesen und Verifizieren einer 121-Regeln-Quelle **führt diese Regeln nicht bereits aus**. Beim neuen K-Multi ist `production_enabled=false` und `hobby_depot=NO_VALUES_BLOCKED` weiterhin korrekt. Hier wird kein K0 als stiller Ersatzwriter genutzt.

Der weitere technische Ausbau muss die neuen K-Multi-Stationen eigenständig implementieren. Erst nach einem echten vollständigen Writer- und LT68-PASS wird der finale WordPress-Import freigegeben. Keine neue WordPress-ZIP und keine kostenpflichtige DataForSEO-Suche.