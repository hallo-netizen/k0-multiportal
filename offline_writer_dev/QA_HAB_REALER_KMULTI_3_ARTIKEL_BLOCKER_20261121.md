# K-Multi realer GitHub-Lauf – Hab & Bewahr – 21.11.2026

Quelle: **neue, unveränderte Original-WordPress-Datei** `texterstellung-k0-export-mit-zuordnung (1)(1).json`, Site-Host `hab-und-bewahr.de`, 3 Artikel, originaler Batch `1f3d002295c0dfe9d82e2fb686b8403a4ff0d48ac6ab29d9bfedaeeceea3376c`.

Original K-Multi-Eingang tatsächlich durch neuen Commit `22b957aa474cf59b5f898ec9b071d62948415131` im Branch `k0-offline-rule-bindings-20261027` ausgelöst. [Echter GitHub-Lauf 44941164877](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44941164877): **success** für die originale *Eingangs- und Zuordnungsprüfung*, NICHT für Artikelproduktion.

Original GitHub-Artefakt `KMULTI-REAL-CURRENT-UPLOAD-ROUTED-NOT-WRITTEN` (ID 14721288745) heruntergeladen und unverändert entpackt. Enthält:
- `KMULTI_SINGLE_UPLOAD_ROUTING.json`: `VALIDATED_WAITING_SHARED_RESEARCH`, Portal `hab_und_bewahr`, 3/3 unverändert.
- `KMULTI_WORKER_HANDOFF.json`: `WAITING_FOR_SHARED_RESEARCH_OWNER`; Artikelarten gebunden als `HAB_RATGEBER`, `HAB_VERGLEICH`, `HAB_RATGEBER`. `writer_allowed=false` für alle drei.
- `KMULTI_SHARED_RESEARCH_ORDER.json`: `WAITING_SHARED_RESEARCH`, Rechercheaufträge vorbereitet, Recherche nicht abgeschlossen.

Original-Sperren im Repo:
1. `offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json`: `OFFLINE_ONLY_NO_PRODUCTION_RELEASE` und `publication_allowed=false`.
2. `offline_rules/portal_bindings/hab_und_bewahr/BINDING_MANIFEST.json`: `writer_ready=false` und `wordpress_enabled=false`.
3. Hab-Regelbücher für `HAB_RATGEBER` und `HAB_VERGLEICH`: `FACHREGELN_FREIGEGEBEN_WRITER_NOCH_NICHT_GETESTET`.
4. `offline_writer_dev/kmulti_authoring_station.py`: dokumentiert und implementiert bewusst **keinen Artikelwriter ohne vollständige belegte Recherche und Qualitätslauf**; nur Offline-Prototyp.
5. `offline_writer_dev/hobby_trial/kmulti_single_release.py`: Kein Writer, originaler Release benötigt vertrauenswürdig signiertes echtes QA-Zertifikat und LanguageTool-6.8-Nachweis. Hobby-spezifische Implementierung nicht als Hab-Writer zulässig.

**Befund:** Kein kompletter Original-K-Multi-Workflow für Hab implementiert/freigegeben. Nicht fälschlich aus einem erfolgreichen Eingangslauf schließen, dass Texte verfasst, LanguageTool angewendet, Qualitätsregeln durchgeführt oder eine WordPress-Datei erstellt wurden. Kein alternativer Weg und kein alter K0 verwendet. **Kein WordPress-Import erstellt**. Um die Nutzer-Hard-Rule einzuhalten, hier technisch belegt stoppen. Nicht eine fiktive Release-Datei oder QA-Prüfungen ausgeben.
