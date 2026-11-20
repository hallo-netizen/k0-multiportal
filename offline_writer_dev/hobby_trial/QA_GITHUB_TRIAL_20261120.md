# K-Multi Hobbydepot – erste echte unabhängige GitHub-Schreibprobe, 20.11.2026

**Es wurde ausschließlich im NEUEN K-Multi-Repository gearbeitet. KEINE K0-Änderung, KEIN K0-Start, KEIN WordPress-Pluginupdate.**

## Bereits belegtes Ergebnis
- WordPress-Originaldatei `texterstellung-k0-export-mit-zuordnung.json` ist **nur historischer Name/Metadatenvertrag**. Drei unveränderte Bogenschießen-FAQ-Aufträge mit gültigen Original-Batch- und Manifest-SHA, drei Canonical-IDs / gebundenen Planplätzen / echten Kategorien.
- Neuer unabhängiger K-Multi-Adapter `offline_writer_dev/hobby_trial/kmulti_hobby_bridge.py`: `prepare` validiert das alte WP-Transportformat `WP_K0_UPLOAD_PACKAGE_V1` und die Originalbestätigung, ohne alten K0-Code zu benutzen.
- Der wirkliche Hobby-FAQ-Regelbuchkandidat unter `offline_rules/portal_bindings/hobby_depot/proposals_20261120/candidate_complete_books/20_FAQ_FULL_SOURCE_CANDIDATE.json` wurde im **GitHub-Runner eingelesen**: Portal Hobby, FAQ und vollständige Quellenliste mit **121 Regeln / 114 HARD**. Das Einlesen ist ausdrücklich **keine** Ausführung der gesamten Qualitätskontrolle.
- Drei **durch ChatGPT als Autorenprobe auf Basis der Hobby-K-Multi-FAQ-Vorgaben geschriebene** Fachtexte (561, 546, 589 Wörter), mit überprüften DSB- und Vereinsquellen und unveränderten Titeln/Kategorien/Artikeltypen. In `offline_writer_dev/hobby_trial/fixtures/kmulti_hobby_3_authored_faq.json`; externe Inhalte werden nicht als eigenständige autonome GitHub-Writer-Produktion ausgegeben.
- Neue unabhängige K-Multi-Quellen-/Identitäts-/Strukturprüfungen. GitHub Actions **echter Lauf 44790109024** am 20.11.2026 **SUCCESS**, die **31 Python-Tests bestanden** (inklusive mutierte Kategorien, andere Portale, veränderte Artikel-IDs, Quelle, Reihenfolge und Ausschluss von Publishing), anschließend echte Hobby-Regelbuch-Bindung und drei Textvorschauen. Archivierter GitHub-Actions-Artifact `KMulti-Hobby-3-FAQ-Offline-Preview-Not-Approved`, ID 14655598544.
- Zusätzlich am unveränderten Original-Hobbydepot-Plugin 0.4.24.18 den echten PHP-Importer `PSERC_System4_Import::normalizePayload` mit den drei K-Multi-Artikeltexten unter dem bestehenden WordPress-kompatiblen Transportformat überprüft: `PSERC_SYSTEM4_PAYLOAD_VALID`, `article_count=3`, `publish_allowed=false`. **Keine WordPress-Datenbank geschrieben.**

## Wichtige Grenze / konkrete nächste Entwicklungsarbeit
**Kein PRODUKTIONS-PASS:** Die drei Texte stammen bislang aus einer **gesteuerten ChatGPT-Autorenprobe**, nicht aus einer autonom laufenden vollständigen GitHub-Autorstation. Die tatsächliche K-Multi-Faktenfreigabe mit eigenen Quellenbelegen, die **vollständige Ausführung** der 121 Regeln, **LanguageTool 6.8** und die verifizierte endgültige WordPress-Draft-Ausgabe stehen aus. Der GitHub-Test hat bewusst `ready_for_wordpress_import=false`. Die bestehende K-Multi-Bindung `hobby_depot=NO_VALUES_BLOCKED`, `production_enabled=false` bleibt intakt. Kein unbewiesener Bypass nach WordPress.

**Test ist sofort möglich** im neuen K-Multi-Repo durch die GitHub-Action mit dem Namen `K-Multi independent Hobby 3 FAQ trial`. Quellcode/31 Tests/drei originalen Aufträge/Autorenprobe unter `offline_writer_dev/hobby_trial/`. GitHub-Testlauf: https://github.com/hallo-netizen/k0-multiportal/actions/runs/44790109024

Die Artikel-Lesevorschau, komplette Testwerkbank und Prüfbericht sind zusätzlich in persönlicher Library `/K-Multi/Hobby-Testwerkbank/` gespeichert. Keine neue Hobby-Plugin-ZIP und keine DataForSEO-Kosten.
