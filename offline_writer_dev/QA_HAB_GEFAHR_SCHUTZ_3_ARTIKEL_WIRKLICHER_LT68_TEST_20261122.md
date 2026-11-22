# Original-K-Multi Hab: Gefahr-&-Schutz-Gestaltungsprobe – erfolgreich, NICHT freigegeben

Datum 22.11.2026. Originalworkflow: https://github.com/hallo-netizen/k0-multiportal/actions/runs/45009404608

## Geprüfte Ist-Fakten
- Original-K-Multi-Autorenstation `offline_writer_dev/kmulti_authoring_station.py` um eine **optionale, explizit zuschaltbare** Formatkontrolle `inspect_hab_editorial_style` erweitert; kein neuer prüfender Owner und kein alter K0-Aufruf.
- **Unveränderte Ursprungsfassung:** `offline_writer_dev/portal_auto/hab_current/hab_3_original_authored_drafts_NOT_RELEASED.json` (Git-Blob `3d7855040a31ff5206d1bb14dabd0c9928143081`).
- **Separate nicht freigegebene Arbeitsfassung:** `offline_writer_dev/portal_auto/hab_current/hab_3_editorial_safety_style_CANDIDATE_NOT_RELEASED.json`.
- Die 3 bestehenden Artikel besitzen in der Arbeitsfassung **je genau einen Merksatz**; Artikel 1 „Abholbox mit Code“ zusätzlich **einen** konkreten „Wichtig“-Hinweis, der einen offengelegten Zugang und notwendige Code-Sperrung behandelt. Die beiden Kamera-Artikel erhalten **keinen künstlichen Warnkasten**, nur Merksatz.
- Ausschließlich **bestehende, im Artikel bereits enthaltene Sätze** in die markierten Hervorhebungen versetzt. Artikelzuordnung, Original-Fünffelder, `plan_slot`, Quelle-Fakten-IDs, Quellenmarker, HTML-Links und H2-Titel bleiben unverändert. Nur die Labels „Merksatz“ (3-mal) und „Wichtig“ (1-mal) sind neue sichtbare Wörter.
- **Format-Checks** erkennen fehlende oder doppelte Merksätze, doppelte Warnboxen, fehlende Textlabels, inhaltlich leere kurze Warnkästen, falsche Platzierung nach dem Fazit und exakte Wiederholung der Merksatz-Aussage im übrigen Artikel. Die **inhaltliche Wahrheit/Dringlichkeit** einer Warnung kann ein solcher Formatcheck ausdrücklich **NICHT** freigeben.
- Opt-in-Eingang `validate_current_hab_author_draft_preflight(..., require_editorial_style=True)`: 3/3 Arbeitsfassungen bestehen bestehende Originalidentität, Herkunfts-/Links-/Strukturprüfung und neuen Formatcheck. Die alte Ursprungsfassung scheitert an der neuen Merksatz-Pflicht **wenn** Opt-in angefordert wird. Standard bleibt **aus**, solange Zusatzregeln nicht redaktionell freigegeben sind.
- **Aktueller GitHub-Actions-Lauf 45009404608 komplett SUCCESS:** 68 bestehende+11 neue Original-Autoren-/Recherchetests, 88 K-Multi-Portal-/Quellentests, 25 Endstrecken-/Owner-Gates und 53 bisherige unabhängige Sprach-/Release-Tests = **234 bestandene technische Python-Tests**. Die 11 neuen Positiv-/Negativfälle liegen in der vorhandenen Datei `offline_writer_dev/test_kmulti_hab_authored_drafts.py`.
- **Echtes gepinntes LanguageTool 6.8**: Drei Originaltexte **PASS [0,0,0]**, drei überarbeitete Texte **PASS [0,0,0]**. Das sind echte unabhängige Sprachläufe, keine Mocks. Eigener Kandidatenreport im Actions-Artefakt `KMULTI-HAB-EDITORIAL-3-REAL-LT68-NOT-RELEASED`.
- Alle **fünf Hab-Originalregelbücher** und die **Original-Draft-JSON** nach dem Lauf mit vorherigen Git-Blob-Werten abgeglichen: **6/6 unverändert**. Originaldatei des GH-Actions-Workflows wurde nur um den realen LT68-Kandidatenlauf ergänzt.
- **Nicht bestätigt:** CSS/Farbgebung des neuen Markups im realen WordPress-Frontend (keine Designplugin-Modifikation und kein Live-Import); semantische Faktenfreigabe; vollständige 110 Original-Hab-HARD-Inhaltsprüfungen; signierter Release-/Import. Deshalb `publish_allowed=false` und **KEINE WordPress-Importdatei**.

## Präziser Stand
**Technische Ergänzung und Probe bestanden.** Redaktioneller Vorschlag und opt-in-Formatprüfung vorbereitet, aber **nicht produktiv verbindlich aktiviert**. Bestehende Freigabesperren bleiben erhalten. K-Multi darf die drei überarbeiteten Entwürfe nicht als freigegebene Importdatei ausgeben.

## Nächste ordentliche originale Station
Nach fachlicher Bestätigung der vorgeschlagenen Merk-/Warnlogik an der vorhandenen Hab-Regelzuständigkeit aktivieren; realen Render-/CSS-Nachweis an der WordPress-Vorschau prüfen; die semantische Original-Fakten- und 110-Regel-Endprüfung mit signiertem Release abschließen. Keine neue Recherche, kein alter K0, kein zusätzliches WordPress-Plugin.
