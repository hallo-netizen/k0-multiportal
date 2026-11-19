## Schritt 8 – Portalneutrale Fakten-Recherchebelege (19.11.2026)

**Prüfgrundlage vor Umsetzung:** Zentrale Zielvertrags-/Konzeptprüfung `offline_writer_dev/ZIELVERTRAG_KONZEPT_ABGLEICH_20261119.md`; gemeinsame Recherche vor erster Textregel-Weiche. Daneben bestehender verbindlicher Recherche-Quellenstandard (`RECHERCHE_STANDARD.md`, Stand 12.09.2026) konsultiert: primäre vertrauenswürdige Quellen, Fakten getrennt von Interpretationen, Datum/Veränderlichkeit, kein selbstbelegter Text.

**Neue Dateien:** `offline_writer_dev/kmulti_shared_research_evidence.py` und `test_kmulti_shared_research_evidence.py`. Genau ein gemeinsamer Owner prüft die Quelle/Beleg-Übereinstimmung; der Auftrag wird nach Keyword/Position, nicht nach Portal oder Artikelform unterschieden. Keine zweite Artikelartentscheidung, keine WordPress-Operation.

**Echte lokale Prüfung:** 8/8 Tests PASS, Git-Blob von lokal geprüftem Python-Modul `03db61ef846f04b484e3e44a7a2e6aa73dece4df`, Tests `82316fcac1fe544be46237e0a943d347cbd2e27d`. Negativtests: kein Quellenabruf, ungedeckte Aussage, Selbstbeleg, unzulässiges http, unvollständiger Batch etc. Vollständiger Prüfbericht `offline_writer_dev/QA_SHARED_RESEARCH_OFFLINE_20261119.json`.

**Grenze:** Quellen sind im Test synthetisch und wurden nur durch eine *fiktive Abruffunktion* zurückgegeben; dieses Modul **holt keine echten Quellen** und bestätigt keine fachliche Wahrheit oder freigegebene Quelle. Deshalb keine echte Recherchefakten-Freigabe, die Schreibweiche bleibt gesperrt, keine E2E/LanguageTool/WP-Ausgabe. Original-K0 und installierte Plugins unverändert.

**Als nächstes:** Tatsächlichen Originalquellenabruf samt zentraler Quellen-Qualitätsentscheidung in genau dieses allgemeine Recherchegleis einbinden und mit echten Quellen belegen. Kein separates Hab-Recherchegleis.
