# K-Multi – Hab-&-Bewahr-Zusatzregeln: bestandswahrender Quellenabgleich
**Datum:** 2026-11-22  
**Prüfart:** vorhandene Regelbücher, ursprüngliche drei Entwürfe und Konzeptentwurf **lesend** gegengeprüft.  
**Status:** OFFLINE-KONZEPTABGLEICH 7/7 BESTANDSCHECKS PASS; NEUE REGELN NICHT AKTIVIERT; **KEINE** 110-HARD-PRÜFUNG, kein signierter Release.

## Einziger redaktioneller Ursprung (nicht hier kopiert)
Repository: `hallo-netizen/affiliate-pferdeportal`  
Branch: `hobbyroom/hab-gebaeude-consistency-audit-20261103`  
Datei: `protocol/PROJECT_MEMORY/PROJEKTE/EIGENTUMSSCHUTZ/KONZEPT/HAB_GEFAHR_SCHUTZ_ZUSATZREGELN_FUENF_BEITRAGSARTEN_20261122.md`  
Dokumentstatus: **BESCHLUSSFERTIGER ENTWURF** – nicht freigegeben.

## Tatsächlich geprüfte Originaldateien
- `offline_rules/portal_bindings/hab_und_bewahr/BINDING_MANIFEST.json`
- `offline_rules/portal_bindings/hab_und_bewahr/rulebooks/10_FAQ.json`
- `offline_rules/portal_bindings/hab_und_bewahr/rulebooks/20_RATGEBER_WISSEN.json`
- `offline_rules/portal_bindings/hab_und_bewahr/rulebooks/30_VERGLEICH.json`
- `offline_rules/portal_bindings/hab_und_bewahr/rulebooks/40_ANLEITUNG_CHECKLISTE.json`
- `offline_rules/portal_bindings/hab_und_bewahr/rulebooks/50_BERICHT_PRAXISFALL.json`
- `offline_writer_dev/portal_auto/hab_current/hab_3_original_authored_drafts_NOT_RELEASED.json`

## Tatsächliche Abgleichsergebnisse (7 einfache deterministische Bestandstests)
1. **PASS** – fünf Hab-Regelbücher gelesen.
2. **PASS** – fünf eigene eindeutige Typ-IDs: HAB_FAQ, HAB_RATGEBER, HAB_VERGLEICH, HAB_ANLEITUNG, HAB_BERICHT.
3. **PASS** – alle fünf Typ-IDs stimmen mit dem vorhandenen K-Multi-Binding-Manifest überein.
4. **PASS** – alle fünf enthalten beide bestehenden gemeinsamen Hab-Regeln `HAB_SACHLICHE_SICHERHEIT` und `HAB_OPTIONALE_AMTLICHE_FUSSNOTENLINKS`.
5. **PASS** – Manuskript-Regelbücher selbst stehen weiterhin auf `FACHREGELN_FREIGEGEBEN_WRITER_NOCH_NICHT_GETESTET`; Manifest `writer_ready=false`, `wordpress_enabled=false`.
6. **PASS** – drei Original-K-Multi-Hab-Artikel vorhanden; `publish_allowed=false` und in **keinem** der drei HTML-Texte derzeit ein Merksatz vorhanden. Letzteres ist **eine neue Gestaltungsanforderung im Entwurf**, kein bestehender Regelverstoß.
7. **PASS** – die Original-Artikelfolge lautet Beratung / Vergleich / Beratung; keine Artikeltyp-Neuentscheidung vorgenommen.

**Prüfgrenze:** Die 7 Tests vergleichen Datenbestand, IDs, Status und Vorhandensein des Wortes „Merksatz“. Sie sind **keine** semantischen, fachlichen oder visuellen Freigabetests und **kein** echter K-Multi-End-to-End-Lauf.

## Gezielte inhaltliche Differenzprüfung
| Vorschlag | Verhältnis zu ursprünglichen Hab-Regeln | Handlung vor möglicher Aktivierung |
|---|---|---|
| Gefahr → Schutz → Grenzen als roter Faden | Vertieft die bereits bestehende Regel `HAB_SACHLICHE_SICHERHEIT`, keine zusätzliche Fakteninstanz | Redaktionellen Schwerpunkt nur im Hab-Typ-Owner; Faktenbelege bleiben bei Original-Owner |
| Zentraler Merksatz, regelmäßig einmal | Neu als visuelles redaktionelles Strukturmerkmal; **in 0/3 vorhandenen Drafts** | Ausgabestruktur/-Rendering erst nach Freigabe und echtem Positiv-/Negativtest anpassen; bestehendes Layout wiederverwenden |
| Selektiver „Wichtig/Achtung“-Hinweis | Schon in CO-Melder-Frontend sichtbar, nicht als Pflicht aller Arten belegt | Gefahr mit Inhalt und nächster sicherer Handlung, keine erzwungene Box |
| Checkliste nur wo nützlich | Bestehende Artikeltyp-Listenpflichten bleiben unberührt | Zwischen sichtbarem Checklisten-Kasten und bestehenden Listen/Abschnitten unterscheiden, keine Originalprüfung aufheben |
| Keine Doppelung von Merksatz und Fazit | Ergänzt bestehende Anti-Wiederholungsregel | Einmalige semantische Kontrolle beim bestehenden zuständigen Textprüfer, kein neuer Parallel-Checker |
| FAQ „die wichtigsten Fragen“ | **Offener Konflikt:** vorhandene Hab-FAQ-Fachart setzt eine Hauptfrage voraus | Keine heimliche Umdeutung. Separate fachliche Unterform-/Typentscheidung vor technischer Umsetzung |

## Bestandsschutz und Folgeprüfungen
- **Keine** fünf Regelbuchdateien verändert, kein Manifest verändert, keine K-Multi-Writerfunktion verändert.
- **Keine** der drei Texte umgeschrieben; bestehende ursprüngliche Fünffelder, `plan_slot`, interne Links, Quelle und Original K0 bleiben unverändert.
- Keine WordPress-/Plugin-Änderungen, kein kostenpflichtiger Recherchelauf.
- Nicht hier als PASS ausgeben: echte fachliche Belegfreigabe, alle 110 HAB-HARD-Regeln, prüfsicheres Markup/Visualisierung im WordPress-Frontend, echte Release-/Importfreigabe.
- Nach redaktioneller Entscheidung: Zusatzregeln **beim jeweils bereits zuständigen Hab-Original-Owner** integrieren; eine einzige inhaltliche Prüfung; neue Positiv-/Negativfälle zu fehlendem/doppeltem/falschem Merksatz, echter/erfundener Warnung, Warnpositionsfehler, bestehendem FAQ-Typ und Fazit-Doppelung ausführen. Danach auf unveränderte übrige K-Multi-Originalkette prüfen.

**Freigabestatus:** **NICHT AKTIV, NICHT IMPORTIEREN, KEIN WORDPRESS-PAKET.**
