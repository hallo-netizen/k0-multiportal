# K-Multi-Büro – Hobbydepot-Eingangsprotokoll: fünf eigene Beitragsarten (21.11.2026)

**Status: ÜBERGABE DOKUMENTIERT, NICHT AKTIVIERT.** Dieser Eintrag ist ausschließlich Protokoll und nicht ausführbarer K-Multi-Programmcode. Der Nutzer hat ausdrücklich vorgegeben, **K0 und K-Multi nicht zu verändern**. Daher bleiben Portal-Routing, globaler Regel-Katalog, Produktionssperren, gemeinsame Recherche, Writer und QA unverändert.

## Woher kommt die Hobbydepot-Übergabe?

- Verbindliche Hobbydepot-Quellen: [eigenständiges Fünfer-Manifest](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/00_MANIFEST.json) und fünf eigenständige Regelbücher im Hobbydepot-Büro, revisionsfest auf Hobbydepot-Commit `11e72a945c10fa5e55efd493a316fd2f56e38e44`. Diese Bücher sind **Hobby-Redaktionsentwürfe, nicht aktive K-Multi-Runtime-Regelwerte**.
- WordPress-Originalexport 0.4.24.18: **ein** `WP_K0_UPLOAD_PACKAGE_V1` mit `word_press_order_receipt.site_host=www.hobby-depot.de` und pro Artikel exakt `title`, `target_keyword`, `category`, `article_type`, `plan_slot`.
- Der bereits vorhandene read-only Portal-Eingang erkennt aus der vorhandenen Hostangabe **einmalig `hobby_depot`**. **Kein zusätzlicher `portal_id`-Parameter in der streng begrenzten Originaldatei**, keine zweite Datei, keine nachträgliche Typentscheidung. Drei historische reale FAQ-Aufträge haben die Portalentscheidung nachgewiesen. Die Prüfung dieser fünf Typen hier ist ausdrücklich **nur der Cross-Repo-Konfigurationsabgleich**, kein neuer WordPress-Echtlauf.

## Cross-Repo-Readback der fünf Original-WordPress-Typen

| Feste MINI-Beitragsart | Eigenes Hobbydepot-Buch | Bisherige K-Multi-Referenz | Bestandsabgleich |
| --- | --- | --- | --- |
| Beratung | [10_BERATUNG.json](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/10_BERATUNG.json) (`HOBBY_RATGEBER_WISSEN`) | `HOBBY_RATGEBER_WISSEN` | passend |
| FAQ | [20_FAQ.json](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/20_FAQ.json) (`HOBBY_FAQ`) | `HOBBY_FAQ` | passend |
| Pflege | [30_PFLEGE.json](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/30_PFLEGE.json) (`HOBBY_PFLEGE`) | `HOBBY_ANLEITUNG_PFLEGE` | abweichend: nicht ohne K-Multi-Freigabe umstellen |
| Vergleich | [40_VERGLEICH.json](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/40_VERGLEICH.json) (`HOBBY_VERGLEICH`) | `HOBBY_VERGLEICH` | passend |
| Anleitung | [50_ANLEITUNG.json](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/50_ANLEITUNG.json) (`HOBBY_ANLEITUNG`) | `HOBBY_ANLEITUNG_PFLEGE` | abweichend: nicht ohne K-Multi-Freigabe umstellen |

**Wichtige fachliche Abgrenzung:** `Pflege` bedeutet bestehende Dinge erhalten, reinigen und warten; `Anleitung` bedeutet eine neue Handlung bzw. ein Projekt in nachvollziehbaren Schritten ausführen. Ihre neuen Hobby-Bücher sind daher eigenständig. Die derzeitige K-Multi-Referenz für beide auf `HOBBY_ANLEITUNG_PFLEGE` bleibt **vorerst exakt wie bisher**. Es wird keine geheime Alias-Lösung, zweite Typentscheidung oder nachträgliche MINI-Umschreibung eingeführt.

**Nicht als sechste WordPress-Beitragsart aktiviert:** Die frühere Idee `Porträt & Bericht` existiert als Fachkonzept, aber nicht als freigegebene ursprüngliche MINI-Art. Ohne bestehenden WordPress-Typ und bestätigte Magazin-Zielkategorie erfolgt keine Zuordnung.

## Prüf- und Quellenbeleg

- **10/10 direkt aus beiden GitHub-Repositories geprüfte Grenztests**: fünf gültige Originaltypen, fünf eigenständige Hobby-Bücher, identische Portal-ID, zwölf redaktionelle Grundregeln je Buch, Status auf Entwurf, alle fünf Typnamen im existierenden K-Multi-Register, genau zwei Abweichungen Pflege/Anleitung, `NO_VALUES_BLOCKED`, `production_enabled=false`, Website-Hosts korrekt, keine Produktionsaktivierung.
- Unveränderte K-Multi-Bestandsquellen zum Prüfzeitpunkt: `offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json` (Git-Blob `811abd6063796369320ecdb8ff953a3467d31ae0`) und `offline_rules/OFFLINE_RULE_BINDINGS.json` (Git-Blob `b5bdc176a1a93af430003f91b6760ccd5ade81db`).
- Unverändertes Hobby-Manifest (Git-Blob `58b92aff0ff8dc4b7f00ab041c7de7ab818a1331`); Bücher in der obigen Tabelle auf feste GitHub-Version `11e72a945c10fa5e55efd493a316fd2f56e38e44` zurückführbar.
- Qualitäts-/Längen-/Tabellenwerte sind **nur redaktionelle Zielvorschläge**. **Kein** stillschweigendes Kopieren und Aktivieren der K0-Formalregeln, keine Behauptung von 121 ausführbaren Prüfungen aus diesen fünf Hobby-Entwürfen. K0 selbst nur lesend als fachliche Inspiration konsultiert.

## Exakte offene Grenze

Die Hobbydepot-Vorbereitung hat den technischen Übergabepunkt erreicht. Eine tatsächliche Umstellung der beiden bestehenden K-Multi-Typreferenzen, die redaktionelle Autorisierung der Werte und eine Produktionsfreigabe dürfen **nicht** aus diesem Bericht heraus abgeleitet werden. Dies erfordert einen ausdrücklich abgegrenzten separaten Integrationsauftrag an K-Multi, den der Nutzer bislang **nicht** erteilt hat.

**Geänderte Dateien dieses Eintrags:** nur diese Büro-/Protokolldatei und ein Link im bestehenden zentralen K-Multi-Standbericht. **Keine** Änderung an K0, K-Multi-Programmcode, K-Multi-Register, K-Multi-Regelwerten oder WordPress.

## KISS-Nachtrag: Zwölf Hobby-Grundregeln jetzt genau einmal (21.11.2026, Folgestand)

Die vorstehend genannten fünf fachlich eigenen Hobbydepot-Beitragsbücher sind **nicht mehr jeweils mit denselben zwölf allgemeinen Regeln befüllt**. Eine reine Dokumentationsbereinigung hat die fünf identischen 12er-Kopien in **eine** eigene Hobbydepot-Grundregeldatei überführt; die fünf Bücher verweisen darauf. Die **12 ursprünglichen Regeltexte** und die 25 **eigenen Typregeln** (4/5/5/5/6) blieben inhaltlich unverändert. Frühere Quellenrevisionen in diesem Protokoll beschreiben den historischen Vorzustand.

- Einziger aktueller gemeinsamer Hobby-Entwurfsstand: [`05_GEMEINSAME_REGELN.json`](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/05_GEMEINSAME_REGELN.json).
- Fünf unveränderte Original-WordPress-Beitragsarten und fünf spezifische Regelbücher: [aktuelles Hobby-Manifest](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/00_MANIFEST.json).
- Real ausgeführt: Original-PHP-Klasse aus **Hobbydepot-Plugin 0.4.24.18** erkennt alle fünf Ursprungsarten und weist die nicht eingeführten Arten `Inspiration` und `Porträt & Bericht` zurück; zusätzlich in der originalen `k0Package()`-Funktion den Paketvertrag, `site_host`, fünf unveränderliche Felder und `publish_allowed=false` direkt nachgelesen. Keine Live-WP-Ausführung behauptet.
- Neuer redaktioneller Readback: **18/18 PASS**, nur zur Dokumentationskonsistenz, [Hobby-QA](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/90_QA_NACHWEIS.json). Bei `Pflege` und `Anleitung` weiterhin ausschließlich die alten **gemeinsamen technischen K-Multi-Referenzen** – ohne heimlichen Umschalter.
- **Absolut keine K-Multi-Programm-/Binding-Änderung:** `KMULTI_PORTAL_REGISTRY.json`, `OFFLINE_RULE_BINDINGS.json`, gemeinsame Qualität, K0 und WordPress-ZIP bleiben exakt unverändert. K-Multi ist weiterhin gesperrt (`NO_VALUES_BLOCKED`). Kein Produktions-/Release-Pass.

## Abschluss des Hobbydepot-seitigen Übergabechecks: 15/15 Original-PHP-Tests

Am 21.11.2026 wurde **das unveränderte Hobbydepot-WordPress-Plugin 0.4.24.18 wirklich als PHP-Code ausgeführt** (isolierte WordPress-Testumgebung, keine WordPress-Live-Seite, fünf ausdrücklich künstliche Testaufträge). [Prüfnachweis im Hobbydepot-Büro](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/96_ORIGINAL_PLUGIN_5_TYPEN_PHP_ECHTTEST_20261121.json). Original-ZIP-SHA256 `03f21ca678f003ab55a2a3a86ccd44c0cceb1ed59b2cb1e6a758b6bb129de19b`.

- `TXE_Workshop::k0Package` liefert für **alle fünf** Originaltypen `Beratung`, `FAQ`, `Pflege`, `Vergleich`, `Anleitung` ein einziges unverändertes Originalformat `WP_K0_UPLOAD_PACKAGE_V1`, Host `www.hobby-depot.de`, Original-Fünffelderaufträge, unveränderte Identitätsbelege und `publish_allowed=false`.
- **15/15** echte Original-PHP-Vertrags-/Negativprüfungen bestanden; `Inspiration` und `Porträt & Bericht` werden im Originalplugin nicht akzeptiert; Manipulation ursprünglicher Aufträge wird zurückgewiesen. Dies ist kein Nachweis echter WordPress-Live-Kategorien, K-Multi-Writer oder finaler Artikelprüfung.
- Die Hobbydepot-Regelquelle ist zusätzlich verschlankt: **zwölf allgemeine Regeln genau einmal**, fünf eigene Artbücher mit zusammen 25 Fachregeln, zwölf zuvor ebenfalls in allen Büchern doppelt enthaltene organisatorische Metadatenfelder zentralisiert; Typregeln/Gliederungen/Textzielvorgaben unverändert. [Hobbydepot-Manifest](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/00_MANIFEST.json).
- Die bisherige K-Multi-Bindung `Pflege` und `Anleitung` → `HOBBY_ANLEITUNG_PFLEGE` ist weiterhin NICHT umgestellt. Die beiden Hobby-Regelbücher sind in eigener Quelle fachlich getrennt. **Keine** Änderung in `KMULTI_PORTAL_REGISTRY.json`, `OFFLINE_RULE_BINDINGS.json`, K-Multi-Code, K0-Code oder WordPress-Plugin.

**Hobbydepot-seitige technische Dateiübergabe vollständig nachgewiesen; K-Multi-Aktivierung und eigene Regelbuchbindung bleiben durch Nutzervorgabe ausdrücklich getrennt und gesperrt.**

## Finale Hobbydepot-Übergabevorbereitung – Originaldatei unverändert (21.11.2026)

**Nur Protokoll, keine Änderung der K-Multi-Ausführung.** Die Hobbydepot-Seite hat ihre vorhandene `00_MANIFEST.json` um den endgültigen **read-only Übergabevertrag** ergänzt. Dadurch ist festgelegt, wie die einzige unveränderte WordPress-Datei `WP_K0_UPLOAD_PACKAGE_V1` ohne zusätzliche Parameter auf fünf Hobby-Redaktionsentwürfe und ein gemeinsames Grundregelbuch verweist.

- [Hobbydepot: verbindlicher Entwurfs-Übergabevertrag](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/00_MANIFEST.json), Abschnitt `handoff_contract`. `word_press_order_receipt.site_host` bleibt alleinige Quelle der Portalidentität. Original `k0_intake.items[*].article_type` ist die **einmalige WordPress-MINI-Entscheidung**. Quelle der jeweiligen eigenen Hobby-Regel ist allein die bereits vorhandene Tabelle `books` in diesem Manifest; kein zweites Mapping und keine zweite Typentscheidung.
- [Hobbydepot: Quellenabgleich/QA](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/90_QA_NACHWEIS.json): **18/18** neue, gezielte GitHub-Readback-Prüfungen. Fünf eigene Hobby-Bücher mit 25 typbezogenen Regeln, ein gemeinsames Hobbybuch mit zwölf Regeln, kein sechster Typ, keine unautorisierte Regelaktivierung.
- Original-WordPress-Eingabebeispiel: drei *echte ursprüngliche Hobby-FAQ-Aufträge*, ausschließlich drei FAQ, nicht fünf tatsächlich veröffentlichte Artikel. Original-WordPress-Code akzeptiert alle fünf Typnamen nach lokalem PHP-Test. Es wurde **kein Live-WordPress→K-Multi→WordPress-Durchlauf** vorgetäuscht.
- Unverändert offene Abweichung: `Pflege` → altes `HOBBY_ANLEITUNG_PFLEGE`, vorbereitet eigenes `HOBBY_PFLEGE`; `Anleitung` → altes `HOBBY_ANLEITUNG_PFLEGE`, vorbereitet eigenes `HOBBY_ANLEITUNG`. Drei andere Typreferenzen sind bereits gleich. Diese Zwei-Referenzen-Grenze darf nur durch einen ausdrücklich autorisierten zukünftigen K-Multi-Integrationsauftrag aufgelöst werden.
- K-Multi bleibt **`NO_VALUES_BLOCKED` / `production_enabled=false`**, K0 unverändert. Keine K-Multi-Registry-, Binding-, Workflow-, Writer- oder Prüfcode-Datei verändert. Das WordPress-Plugin 0.4.24.18 blieb **bytegenau erhalten**; lokales ZIP-SHA256 `03f21ca678f003ab55a2a3a86ccd44c0cceb1ed59b2cb1e6a758b6bb129de19b` und ZIP-Inhaltsprüfung erfolgreich.

**Grenze dieses Nachtrags:** nachgewiesene Hobbydepot-seitige *Vorbereitung*, keine produktive Artikel-Freigabe und kein vorweggenommener K-Multi-Umbau.

## Erster tatsächlich ausgeführter Hobbydepot-→-K-Multi-Eingangstest – PASS 15/15 (21.11.2026)

**Ausgeführt, nicht nur gelesen:** Die originale Python-Datei `offline_writer_dev/portal_auto/kmulti_portal_entry.py` wurde lokal geladen und auf `verify_source()` sowie `build_worker_handoff()` getestet. Die Python-Datei ist über Git-Blob `be4cd4884b82b324453624a4897f4763e09a778f` **bytegenau** identisch mit dem unveränderten Original im K-Multi-Büro, ebenso die Portalregistry über `811abd6063796369320ecdb8ff953a3467d31ae0`.

**Eingabe:** die aus `offline_writer_dev/portal_auto/fixtures/original_wordpress_hobby_3.json` nachgebildeten **drei bestehenden Hobby-FAQ-Aufträge**. Die JSON-Eingabedatei wurde nach Quelldaten reproduziert, nicht als byteidentische GitHub-Datei ausgegeben. Die beiden gespeicherten ORIGINAL-Prüfsummen `batch_sha256=c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de` und `manifest_sha256=208dbf523da3c71f489b67808b3848d1c5ddc1a9860199796b5ef44d5a9a84e2` bestanden durch den originalen K-Multi-Code. Die Prüfsummen sind keine fälschlich behauptete Aussteller-Signatur.

**Positiv:** `www.hobby-depot.de` → `hobby_depot`, **3/3 FAQ → HOBBY_FAQ**, alle ursprünglichen fünf Felder unverändert, `VALIDATED_WAITING_SHARED_RESEARCH` → `WAITING_FOR_SHARED_RESEARCH_OWNER`. Die Anwendung der Artikelregeln beginnt weiterhin erst nach der gemeinsamen Faktenrecherche. `writer_allowed=false`, `publish_allowed=false`, `portal_rulebooks_loaded=false`, `legacy_k0_called=false`.

**Negativ:** Zusätzlich sechs gezielte Fehlerfälle korrekt gesperrt: unzulässiges neues Portal-Feld; manipulierte Artikel-Metadaten; nicht registrierte Website trotz gültiger Prüfsummen; sechste unbelegte Artikelart trotz gültiger Prüfsummen; vorzeitige Freigabe zur Veröffentlichung; abweichende gebundene Auftragsdaten.

**Gesamt:** 15/15 geprüfte Bedingungen **PASS**; echtes K-Multi-Eingangsprogramm lokal ausgeführt, **kein** WordPress-Live-Test und **keine** komplette Recherche-/Writer-/121-Regel- oder Veröffentlichungsprobe.

**Belege:** [Hobbydepot-Büro, testtechnischer Bericht](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/97_ERSTER_ECHTER_KMULTI_EINGANGSTEST_20261121.json); lokaler vollständiger Testdatensatz `/mnt/data/hobby_kmulti_first_test/erster_kmulti_echttest_hobbydepot_20261121.json` (SHA256 `00f42f65654a77bae0f747d87a29831eeb5e916e9c25979fdf748790bdbb96b8`).

**Noch offen, unverändert:** K-Multi global `NO_VALUES_BLOCKED`; `Pflege` und `Anleitung` zeigen beide weiter auf `HOBBY_ANLEITUNG_PFLEGE`. K0, K-Multi-Programm, K-Multi-Registry, K-Multi-Regelbindung und WordPress-Plugin wurden **nicht** geändert.

## Neuer echter Drei-Artikel-Test: ursprünglicher WordPress-PHP-Importer + aktuellster LT68-Beleg (21.11.2026)

[**Vollständige Testergebnis-Zusammenfassung im Hobbydepot-Büro**](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/98_ERSTER_DREI_ARTIKEL_WP_IMPORT_FORMAT_PHP_TEST_20261121.md)

**Echter Test: 14/14 gezielte Checks bestanden.** Die drei vollständigen aktuellen Bogenschießen-FAQ-Artikeltexte wurden anhand der **echten LanguageTool-6.8-HTML-Prüfsummen** exakt rekonstruiert, nicht aus neuen Beispielartikeln abgeleitet. Dann wurde der **unveränderte originale PHP-Importer** `PSERC_System4_Import::normalizePayload` aus Hobbydepot-WordPress-Plugin **0.4.24.18** mit exakt diesen drei Texten tatsächlich aufgerufen. Antwort `PSERC_SYSTEM4_PAYLOAD_VALID`, **drei** Entwürfe, `publish_allowed=false`; alle drei PHP-HTML-Prüfsummen stimmen mit dem echten geprüften K-Multi-Text überein. **Sechs** absichtlich manipulierte Testeingaben wurden durch denselben originalen PHP-Importer gesperrt.

**Echte aktuelle K-Multi-Artefakte zusätzlich erneut abgerufen und gelesen:**
- [LanguageTool 6.8, GitHub-Lauf 44889447704](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44889447704), Artefakt 14701297107: **3/3 PASS, null offene Sprachbefunde**. Das frühere Artefakt 14700868936 hatte noch 2/3 – ist **veraltet**. Das DSB-Fachwort `Instinktivbogen` wurde in der aktuellen bereits vorhandenen Originalsprachprüfung wortgenau und mit Quelle korrekt anerkannt. Keine unberechtigte Wortveränderung.
- [Faktentestaudit, GitHub-Lauf 44889232903](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44889232903), Artefakt 14701621025: 30/30 Absätze erfasst, 10 Originalquellen jeweils einmal abgerufen, 16 originale Textstellen belegt, **`research_complete=false`**.

**Exakter Stand / nächste wirkliche Grenze:** Technische WordPress-Dateikompatibilität **JA**, reale LanguageTool-6.8-Sprachprüfung **JA**. **Noch keine** verbindliche Gesamt-Quellen-/Autorenfreigabe, kein eigenständiger vollständig abgearbeiteter 121-Regel-Gesamttest, kein aktives Hobby-K-Multi-Regelbuch (`NO_VALUES_BLOCKED`). Daher **keine Importdatei zur Installation oder Veröffentlichung**. `Pflege`/`Anleitung` unverändert auf gemeinsamem altem K-Multi-Verweis; die drei getesteten FAQ sind richtig `HOBBY_FAQ`.

**Keine K-Multi-Codeänderung oder Aktivierung, kein K0-Aufruf, kein WordPress-Plugin-Umbau.** Die PHP-Probe ist ein isolierter Originalfunktionstest ohne WordPress-Datenbank-Schreibvorgang. Lokaler Chat-Testbericht `HOBBYDEPOT_ERSTER_ARTIKEL_FORMATTEST_ERGEBNIS_20261121.json` mit SHA256 `979f0b1c0b8e66f5ee35cea9a94551a624e1b1fd13ac70983c13b1bb510509a9` beweist die tatsächlichen Einzelantworten.

## 21.11.2026 – Neuer echter K-Multi-Freigabetest 84/84: PASS für Sicherheit, kein Artikel-Release

**GitHub Actions wurde auf Nutzerauftrag tatsächlich neu ausgeführt:** [Lauf 44889447701, neuer Job 136912190598](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44889447701/job/136912190598). Jobprotokoll direkt ausgelesen: **31 Eingangs-/Bridge-, 25 Freigabe-, 12 LanguageTool-Adapter- und 16 sichere-Dateiausgabe-Prüfungen, insgesamt 84/84 PASS**. Zusätzlich nachgewiesen: ungültige echte Freigabe -> **keine WordPress-Datei**; eine absichtlich hinterlegte veraltete WordPress-Datei wird beim gesperrten nächsten Lauf entfernt.

**Tatsächliches Original-Gate-Ergebnis gegen aktuellen, nicht freigegebenen Hobby-FAQ-Regelbuchkandidaten:** `BLOCKED_NO_WORDPRESS_IMPORT_FILE / HOBBY_FORMAL_RULEBOOK_NOT_APPROVED`, 3 Hobby-FAQ-Aufträge, `old_k0_called=false`, `publish_allowed=false`. Kein stiller K0-Aufruf, keine fingierte Autoren-/Research- oder 121-Regel-Zertifizierung. Positive signierte Freigabe-Unit-Tests sind nur synthetische Programmtests, keine echten Artikelprüfungen. Dieser erneute GitHub-Lauf startete vom historischen Originalcode-Checkout `1094c8399fae2671ebcd5d12a7c8172d7f7d79d1`; **neun relevante Modul-/Test-/Kandidatenbuch-Blobs wurden anschließend gegen den aktuellen Branch gelesen: alle bytegleich**.

**Unabhängige bestehende Realitätsbelege unverändert:** Echte LT68-Prüfung der drei aktuellen Texte war bereits [3/3 PASS](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44889447704); zehn verschiedene Originalquellen/30 Absätze/16 Belege im Quellencheck, `research_complete=false`. WordPress Original-PHP-Importer hat alle drei tatsächlichen Texte im Vorschauformat angenommen, das ist **keine Freigabe**.

**Was jetzt konkret noch fehlt:** genehmigtes Hobby-Regelbuch sowie vollständiger signierter Quellen-, Autoren- und 121-Regel-Qualitätsbeleg. Das darf nicht durch bloßes Umbenennen von Entwürfen oder künstliche Zertifikate umgangen werden. `hobby_depot=NO_VALUES_BLOCKED`, `production_enabled=false`, zwei getrennte Hobby-Fachregeln `Pflege`/`Anleitung` noch nicht im unveränderten K-Multi-Verweis aktiv.

[**Testprotokoll im Hobbydepot-Büro**](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/99_KMULTI_GITHUB_ERNEUT_GELAUFEN_84_84_20261121.md) und JSON-Prüfbericht im Chat `HOBBYDEPOT_KMULTI_FREIGABETEST_20261121.json`. **Es wurden ausschließlich bestehende Tests ausgeführt; keine Programm-/Registry-/Original-Plugin-Datei geändert.**

## Neu: echtes Hobbydepot-Fachregeln-/FAQ-Reifeaudit 54/54 (21.11.2026)

**Anlass:** Das erste reale WordPress-/K-Multi-Transport- und Freigabe-Sperrtestpaket (84/84 erfolgreiche K-Multi-Regressionsprüfungen) wurde bereits belegt. Als nächster Schritt wurde **auf der Hobbydepot-Seite** der tatsächliche fachliche Entwurfsstand für die ursprünglichen WordPress-Beitragsarten gegen die drei **unveränderten realen FAQ-Autorenproben** geprüft. Das ist ausdrücklich **keine** neue K-Multi-Ausführung, Genehmigung oder ursprüngliche K0-Regelübernahme.

**Neue Original-Quellnachweise im Hobbydepot-Büro:**
- [100: Formale Fünf-Typen-Freigabevorlage](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/100_HOBBY_FACHREGELN_FORMALE_FREIGABEVORLAGE_20261121.json) – **nur redaktionell vorbereitet, NICHT genehmigt/aktiv**, genau fünf WordPress-MINI-Typen `Beratung/FAQ/Pflege/Vergleich/Anleitung`; zwölf gemeinsame Regeln genau einmal, 25 eigentypische Hobby-Regeln; WordPress-MINI bleibt Eigentümer der einmaligen Artwahl.
- [101: Drei konkrete FAQ-Artikel gegen Hobby-eigene Ziele](https://github.com/hallo-netizen/affiliate-pferdeportal/blob/work/texterstellung-hobby-hab-arbeitskopien-20261116/protocol/PROJECT_MEMORY/PROJEKTE/HOBBYRAUSCH/TEXTERSTELLUNG/BEITRAGSREGELN_EIGENSTAENDIG_20261121/101_HOBBY_FAQ_3_ARTIKEL_KONKRETE_CHECKS_20261121.json) – **3 × 14** ausgeführte deterministische Text-/Identitäts-/Quellen-Format-Checks plus **12** GitHub-Quellen-/Regelzuordnungs-Checks, zusammen **54/54 PASS**. Keine neue Recherche, keine inhaltliche Endfreigabe.

**Nachgewiesener, bisher verdeckter Regelkonflikt:** Der alte `20_FAQ_FULL_SOURCE_CANDIDATE.json` enthält ausdrücklich **nicht freigegebene** fremde Ausgangswerte von **750–900 Wörtern, mindestens 4 H2, 16 Absätzen und einer Tabelle, sofern kein Ausnahmegrund**. Die ursprünglichen drei Hobby-FAQ-Texte haben tatsächlich **561/545/593 Wörter, je 3 H2 und je 10 Absätze**; sie erfüllen jeweils die im eigenen Hobbydepot-Büro **nur vorgeschlagenen** FAQ-Orientierungswerte **500–800 Wörter, 2–4 H2**, nicht die ungeprüft kopierten alten Zahlen. **Keine künstlichen Füllabschnitte, Pflicht-Tabellen oder nachgelagerten Freigabeentscheidungen** erzeugen. Die älteren Fremdzahlen dürfen erst nach ausdrücklicher separater fachlicher und technischer K-Multi-Entscheidung überhaupt als Regeln diskutiert werden.

**Die konkrete Freigabelücke bleibt fachlich und technisch nachvollziehbar:**
1. Vollständige verlässliche gemeinsame Quellen-/Autorenfreigabe einschließlich Artikelbelege fehlt; das vorhandene 30-Absatz-Audit bleibt `research_complete=false`.
2. Die fünf Hobby-Regelbücher sind **Entwürfe**; aus dem vorhandenen Quellenkatalog mit 121 Regeln wurde **nicht** jeder Inhaltspunkt durch einen genehmigten K-Multi-Checker ausgeführt.
3. K-Multi `OFFLINE_RULE_BINDINGS.json` bleibt `hobby_depot=NO_VALUES_BLOCKED` und `production_enabled=false`. Die derzeitigen K-Multi-Verweise für `Pflege` und `Anleitung` teilen noch `HOBBY_ANLEITUNG_PFLEGE`; sie sind nicht stillschweigend geändert worden. Die drei untersuchten FAQ-Aufträge betreffen diesen Zweig nicht.
4. LanguageTool 6.8 wurde zuvor **echt** durchlaufen (3/3 PASS), WordPress-Original-PHP nahm drei HTML-Entwürfe an (nur Format), die K-Multi-Freigabesperre ist durch erneuten echten GitHub-Runnerlauf bewiesen. **Kein freigegebener WordPress-Import, keine eigenmächtige K0-/K-Multi-Aktivierung.**

**Änderungen dieses Nachtrags:** genau **eine Büro-Textdatei** in K-Multi; kein K-Multi-Programmcode, kein Registry-/Binding-Wert, kein K0, kein WordPress-Plugin.
