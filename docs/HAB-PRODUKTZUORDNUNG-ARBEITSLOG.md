# Hab und Bewahr – dauerhaftes Arbeits- und Prüfprotokoll Produktzuordnung

**Arbeitszweig:** `test/hab-productmatch-20261204`  
**Produktivzweig:** unverändert  
**Letzte Aktualisierung:** 05.12.2026  
**Verbindlich:** bestehender Zielvertrag, KISS, keine doppelten Entscheidungen, keine nachgelagerten fachlichen Prüfungen.

## 1. Zielvertrag

- Bestehende 149 Beiträge und vorhandene Produkte einmalig abgleichen.
- Neue oder tatsächlich geänderte Beiträge/Produkte nur einmal fachlich bewerten.
- ChatGPT entscheidet nach Bedeutung des Artikels und tatsächlicher Produktfunktion; keine bloße Wort- oder Kategoriegleichheit.
- Eindeutige Zuordnung speichern; bei Unsicherheit oder fehlenden Nachweisen keine Produktkarte.
- Keine zusätzlichen manuellen Einzelimporte im späteren Regelbetrieb.
- Keine Änderung an K0, K-Multi oder der Textmaschine.
- Bestehende Affiliate-Links, Freigaben, eBay-Steuerung und Frontend-Funktionen nicht beschädigen.
- Kein Plugin-Release, bevor ein echter Ende-zu-Ende-Test erfolgreich ist.
- Jeder Test und jede Entscheidung wird in diesem Protokoll und mit GitHub-Laufnachweis festgehalten.

## 2. Tatsächlicher Ausgangsbestand

Quelle: `hab-und-bewahr-artikelprodukte-diagnose-20261204(1).json`, Original-WordPress-Diagnose vom 04.12.2026 12:38:42 UTC, Affiliate-Zentrale 0.1.54-rc57, Artikelschema 1.13.

| Bestand | Nachweis |
|---|---:|
| Vorhandene Beiträge | 149 |
| Gespeicherte idealo-Einträge | 254 |
| Davon konkrete Produkt-Feed-Einträge | 228 |
| Davon allgemeine idealo-Vergleichslinks | 26 |
| Beiträge mit bisheriger Zuordnung | 10 |
| Beiträge ohne bisherige Zuordnung | 139 |
| Konkrete Produkt-Feed-Einträge in den 10 Zuordnungen | 0 |

Alle 254 Einträge werden im Diagnoseexport als aktiv und mit Bild-/URL-Vorhandensein geführt. Das ist **kein Beleg**, dass die tatsächliche Partner-URL, GTIN oder Feed-Freigabe in diesem Export vorliegt.

Bei allen 254 Einträgen sind `auto_topic_label` und `match_keywords` leer; `page_id` ist 0. Der Export enthält keine originalen Anbieter-Kategoriepfade, keine GTIN und keine tatsächlichen Tracking-URLs. Im Bestand sind ausschließlich idealo-Einträge enthalten, keine eBay-Angebote.

## 3. Prüfung der zehn bestehenden Zuordnungen

Die zehn vorhandenen Zuordnungen sind sämtlich allgemeine Vergleichslinks (`idealo_family_deeplink_v1`), keine konkreten Einzelprodukte.

Erste fachliche Sichtprüfung anhand der realen Artikel- und Produktbezeichnungen:

- **5 wahrscheinlich passend:** allgemeine Video-Türsprechanlagen-Links bei passenden Sprechanlagen-Beiträgen.
- **3 unklar:** Türspion-Beitrag mit allgemeinem Bewegungsmelder-Link; Gira/Fingerprint-Beitrag und Türöffner-Beitrag mit einem allgemeinen Video-Türsprechanlagen-Link. Die besonderen Funktionen sind nicht belegt.
- **2 klar falsch:** Verbrennungsluftzufuhr am Schornstein → Überspannungsableiter; Warnschild für Überwachungskamera → Rauchmelder.

Diese Prüfung ist eine ChatGPT-Fachbewertung der vorhandenen Bezeichnungen, keine unabhängige Experten-Goldstichprobe. Sie zeigt aber, dass die bisherigen zehn Statuswerte `ready` nicht automatisch als fachlich richtig gelten dürfen. Die beiden falschen und drei unklaren Zuordnungen dürfen nicht ungeprüft übernommen werden.

## 4. Erste neue Kandidaten aus dem echten Bestand

| Beitrag | Vorhandene Produktkandidaten | Vorläufige Bewertung |
|---|---|---|
| CO-Melder zu Hause (990019) | 9 konkrete CO-Melder (u. a. Alecto, FireAngel, Kidde, Netatmo, Xsense, Olympia) | Starker Titel-/Themen-Treffer |
| Kameraattrappe für außen (990970) | Renkforce Dummy-Kamera (990170) | Starker Titel-Treffer |
| Siedle Türsprechanlage mit Kamera (990714) | Siedle IP-Video-Türsprechanlage (990314) | Starker Marken-/Produkttreffer |
| Video-Gegensprechanlagen für Mehrfamilienhäuser (990899) | Balter 3-Familien- und Grothe 2-Familien-Anlage | Starker Titel-Treffer |
| E-Bike-Akku vor Diebstahl schützen (991122) | ABUS Bosch-Rahmenakku-Schließzylinder Gen. 2 (990087) | Bedingt: nur für passende Bosch-Akkus |
| Wohnmobil vor Einbruch schützen (991125) | Thitronik-Fahrzeug-Alarmanlagen (990169/990171/990172) | Bedingt: Fahrzeug-/Modellkompatibilität fehlt |

Das sind Kandidaten aus realen Titeln und vorhandenen WordPress-Produkt-IDs. **Keine dieser Kandidaten ist damit bereits für die Live-Ausgabe freigegeben.** Die konkreten Partnerlinks und Original-Feedfelder müssen aus dem autorisierten Import belegt werden.

## 5. Bisherige Tests und ihre Grenzen

1. Erster isolierter GitHub-Smoke-Test: 14/14 technische Schutzprüfungen bestanden. Er prüfte den Testablauf und das Sperren nicht belegter Karten, nicht die vollständige semantische Qualität und nicht WordPress live.
2. Die ältere unabhängige Produkt-Stichprobe mit 28 echten Titeln, aber angenommenen Anbieter-Kategorien, ergab 21/28 richtige und 7/28 falsche Zuordnungen. Deshalb ist ein reiner Kategorienübersetzer nicht freigegeben.
3. Der lokale Steckspiel-Test mit 149 Artikeln und 254 Produktbezeichnungen belegt die technische Grundidee, aber nicht die echten Feed-Felder oder eine Live-Übernahme.
4. Der Original-MINI-/K-Multi-Übergang und der dauerhafte WordPress-Schreibweg sind noch nicht Ende-zu-Ende nachgewiesen.

## 6. Aktuelle Sperren

- Keine WordPress-Schreiboperation ausgeführt.
- Keine Live-Produktkarte verändert.
- Kein Produktivplugin geändert oder installiert.
- K0 und K-Multi nicht verändert.
- Kein eBay-Datenbestand vorhanden, der in diesem Lauf geprüft werden könnte.
- Keine echte WordPress-Testverbindung mit Schreibrecht in diesem Lauf verfügbar.
- Originale idealo-Feedfelder (Anbieter-Kategorie, GTIN, tatsächlicher Tracking-Link und Freigabe) fehlen im Diagnoseexport.

## 7. Nächste Schritte – in dieser Reihenfolge

1. Originale Feed-Rohfelder aus dem vorhandenen idealo-Importpfad reproduzierbar auslesen; keine öffentliche Suche als Ersatz und keine erfundenen Links.
2. Bestehende zehn Zuordnungen anhand echter Produkte und Artikelinhalte korrigieren bzw. sperren – nur in der Testumgebung.
3. Den gesamten Bestand einmalig direkt nach Bedeutung abgleichen: Artikelbedarf gegen Produktfunktion. Keine zusätzliche Produktgruppen-Übersetzung und keine manuelle Synonymliste.
4. Positiv-, Negativ- und Unsicher-Fälle auf einer vorher festgelegten, nicht zur Entwicklung verwendeten Stichprobe testen.
5. Erst danach einen echten WordPress-Testbeitrag automatisch mit einer belegten Produktkarte verbinden und die sichtbare Ausgabe prüfen.
6. Bei unveränderten Daten darf keine neue fachliche Entscheidung entstehen. Erst nach bestandener Ende-zu-Ende-Prüfung über eine Plugin-Version sprechen.

**Freigabestatus: NO-GO für Live-Ausgabe und Plugin-Release.**  
**Arbeitsstatus: Bestandsprüfung und Testvorbereitung laufen.**

## 8. Laufprotokoll 05.12.2026 – vollständiger Bestandsstatus und Altzuordnungen

- GitHub Actions Lauf: **47500030543**, Status **success**.
- Workflow: `Hab – echter Bestandsabgleich und Altzuordnungsprüfung`.
- Prüfzweig: `test/hab-productmatch-20261204`; Produktivzweig `main` und Original-K-Multi-Branch wurden nicht verändert.
- **23/23 technische Bestands- und Schutzprüfungen bestanden.**
- Fachliche Sichtprüfung der 10 vorhandenen Zuordnungen: **5 wahrscheinlich passend, 3 unklar, 2 falsch**.
- Vier starke Kandidaten aus dem echten Bestand dokumentiert (CO-Melder, Kameraattrappe, Siedle-Video-Türsprechanlage, Mehrfamilien-Video-Türsprechanlage); zwei weitere Fälle bewusst nur bedingt vorgemerkt (Bosch-E-Bike-Akku, Thitronik-Fahrzeugalarm).
- GitHub-Prüfbericht als Artefakt `HAB-BESTAND-AUDIT-20261205`, 90 Tage aufbewahrt.
- Laufprotokoll: https://github.com/hallo-netizen/k0-multiportal/actions/runs/47500030543
- Ergebnisdatei: `HAB_BESTAND_AUDIT_RESULT.json`.

**Bedeutung des PASS:** Die Originalzahlen, die vorhandenen Altzuordnungen, die bekannten Fehlzuordnungen und die Sperrregeln sind reproduzierbar geprüft. Es ist **kein** Nachweis für eine Live-Produktkarte oder eine automatische semantische KI-Verarbeitung.

**Nächster Blocker für den ersten WordPress-Livetest:** Der Original-idealo-Feed muss seine tatsächlichen Kategorie-/GTIN-/Trackingfelder liefern, und es wird ein authentifizierter WordPress-Testzugriff benötigt. Die Diagnoseflags `has_url` und `has_image` ersetzen diese Originalfelder nicht. Bis dahin bleibt jede neue Zuordnung nur Kandidat; die zwei falschen und drei unklaren Altzuordnungen bleiben gesperrt.

## 9. Erweiterung des Bestands-Audits – 05.12.2026

- Ergänzt wurden echte Negativfälle zum CO-Melder-Beitrag: Prüf-/Montagezubehör und reine Rauchmelder werden ausgeschlossen; Rauch-/CO-Kombigeräte bleiben bedingt.
- Ergänzt wurden direkte Titelprüfungen für CO-Melder, Dummy-Kamera, Siedle-Video-Türsprechanlage und Mehrfamilienanlage.
- Ein Zwischenlauf scheiterte ausschließlich an einem Syntaxfehler im neu ergänzten Python-Berichtsschreiber (wörtlicher Zeilenumbruch). Ursache behoben in Commit `cc1b237075ee195913e0188a089386b04d927401`; dies war kein Produkt- oder WordPress-Fehler.
- Der endgültige Lauf wird nach dieser Korrektur einmalig abgewartet und im Anschluss hier eingetragen.

## 10. Abschließender Lauf des erweiterten Bestands-Audits – 05.12.2026

- Endgültiger Workflow-Lauf: **47500270743**, Ergebnis **success**.
- **29/29 Prüfungen bestanden.** Darin enthalten: echte Bestandszahlen, zehn Altzuordnungen, vier starke Kandidaten, zwei bedingte Kandidaten sowie Ausschluss von CO-Prüfgas, Befestigungszubehör und reinen Rauchmeldern beim CO-Melder-Beitrag.
- Fachliche Sichtprüfung der Altzuordnungen bleibt: **5 wahrscheinlich passend, 3 unklar, 2 falsch**.
- Prüfbericht-Artefakt: `HAB-BESTAND-AUDIT-20261205`, 90 Tage aufbewahrt.
- Laufprotokoll: https://github.com/hallo-netizen/k0-multiportal/actions/runs/47500270743
- Ergebnisdatei: `HAB_BESTAND_AUDIT_RESULT.json`.
- Das Workflow-Filter wurde so angepasst, dass reine Dokumentationsänderungen keine erneuten Tests auslösen. Dadurch bleiben Prüfungen auf tatsächliche Code-/Testdatenänderungen beschränkt.

**Abschluss dieser Etappe:** Bestandsaufnahme und fachliche Erstprüfung sind dauerhaft protokolliert. Die automatische WordPress-Übernahme ist noch nicht live getestet. Kein Produktivplugin, kein WordPress-Beitrag, kein K0-/K-Multi-Ablauf wurde geändert.

## 11. Vorbereitung des ersten WordPress-Livetests – 05.12.2026

**Ausgewählter Einzeltest:** veröffentlichter Beitrag `990970 – Kameraattrappe für außen auswählen` gegen konkretes Feed-Angebot `990170 – Renkforce Einbruchschutz Alarmanlage Dummy-Kamera (419706)`. Die Bezeichnungen passen unmittelbar zusammen; damit ist der Test einfach und hat wenig Interpretationsspielraum.

Vor einer WordPress-Schreiboperation müssen noch zwei Dinge belegt werden:
1. Der originale idealo-Import liefert für Produkt 990170 den tatsächlichen freigegebenen Tracking-Link und die nötigen Originaldaten.
2. Eine authentifizierte WordPress-Testverbindung ist aktiv und erlaubt den Zugriff auf die bestehende Affiliate-Zentrale. Die Verbindung muss zuerst auf eine Test-/Staging-Installation zeigen.

**Verbindungsstatus am 05.12.2026:** Die WordPress-App ist verfügbar, aber nicht verbunden. Deshalb gab es keinen WordPress-Schreibzugriff und keine Produktkartenänderung. Der nächste Live-Test ist vorbereitet, aber noch nicht ausgeführt.

**Getrenntes Parallelereignis:** Während dieses Prüfauftrags hat die eigenständige K-Multi-Automation auf dem Originalzweig einen Hobby-Auftrag gespeichert (Commit `b13ffa80edac904e5c5c776df970ae6ee6f826e4`, Autor `kmulti-original-hobby-live-intake`, Dateien unter `kmulti_approved_rulebooks/` und `kmulti_author_jobs/`). Dieser Commit stammt nicht aus dem Produktzuordnungstest. Unsere Produktzuordnungsänderungen liegen ausschließlich im Zweig `test/hab-productmatch-20261204`; `main` blieb unverändert.


## 12. Original RC58-Entscheidungsliste und Korrektur – 05.12.2026

**Wichtige Korrektur der bisherigen Arbeitsannahme:** Das Originalplugin RC58 besitzt bereits den offiziellen iPN-Produktfeed-Abruf. Es gibt keinen fehlenden Importweg und keinen Grund, einen neuen zu bauen. Die Diagnose enthält die Rohfelder nicht; RC58 ruft sie über die vorhandene iPN-API für die Hab-Werbefläche ab. Ein echter Abruf wurde in diesem Auftrag noch nicht ausgeführt, weil die aktuelle authentifizierte WordPress-/iPN-Verbindung nicht verfügbar ist.

### 12.1 Tatsächlicher Stand der bestehenden Artikel

Aus dem Originalarchiv `HAB-Affiliate-0.1.55-rc58-KI-AUSWAHL-UND-IDEALO-ABDECKUNG.zip`:

- 149 Artikelentscheidungen im Manifest.
- 149/149 Artikelnummern und Titel stimmen mit dem Original-WordPress-Export überein.
- 16 Artikel hatten konkrete Produktauswahlen mit insgesamt 27 Produktverweisen.
- Alle 27 Produkt-IDs, Titel und Quellen stimmen mit konkreten Produkten im gespeicherten Bestand überein.
- 64 Artikelentscheidungen enthalten zusätzlich einen erkannten Produktbedarf; zwei dieser Artikel haben zugleich bereits ein konkretes Angebot.
- Statusverteilung im Originalmanifest: 16 `prepared`, 62 `feed_gap`, 71 `not_commercial`.
- 61 Produktfamilien mit 70 Artikelverknüpfungen.

Das ist die vorhandene einmalige fachliche Entscheidung für den 149er-Bestand. Es muss nicht erneut jeder Artikel von vorn entschieden werden.

### 12.2 Nachweisbarer Fehler im Original-PHP-Feedmatcher

Der bisherige 28-Fälle-Holdout prüfte den allgemeinen Kategorienübersetzer, nicht den vollständigen RC58-Artikelplan. Deshalb wurde zusätzlich die originale PHP-Methode `PPAR_Idealo_Trait::idealo_match_feed_row_to_concept` lokal ausgeführt.

- 29 reale Produkttitel (28 vorhandene Holdout-Fälle plus E-Bike-Akkuschließzylinder).
- Sechs Produktfamilien mit den Originalbezeichnungen aus dem Hab-Bridge-Code: Alarmanlage, Bewegungsmelder, Video-Türsprechanlage, Rauchmelder, Kohlenmonoxidmelder und Schließzylinder.
- Anbieter-Kategorien waren Testwerte, weil sie im Diagnoseexport fehlen.
- Ergebnis: **11 falsche Zuordnungen, 0 übersehene Positivfälle**.
- Falsch zugeordnet wurden unter anderem: Rauch-/CO-Kombigeräte als reine CO-Melder, Warn-Aufkleber als Alarmanlage, Auto-/Wohnmobilalarmanlagen als allgemeine Alarmanlagen, Bewegungsmelder-Module, eine Türsprechanlagen-Außeneinheit und ein E-Bike-Akkuschließzylinder als Türschließzylinder.
- Der originale Hab-Bridge-Katalog liefert derzeit keine negativen Ausschlussmarker (`hard_negative_markers` ist leer).

**Folge:** Der allgemeine Produkt-Feedmatcher ist für eine pauschale Produktfreigabe noch nicht sicher. Die bestehende Artikelauswahl ist enger, aber auch dort wurde ein konkreter Fehler gefunden. Kein Live-Release.

### 12.3 Korrektur der sechs betroffenen Artikelentscheidungen

Das Produkt `990318 – Philips WelcomeHive Pro 2 Video-Türsprechanlage WLAN Außeneinheit Aluminium` ist eine Außeneinheit, kein vollständiges Türsprechanlagen-Set. RC58 hatte es in sechs Beiträgen als vollständiges Angebot ausgewählt.

Im isolierten Korrekturkandidaten wurde es aus allen sechs Entscheidungen entfernt:

- `990608`, `990710`, `990712`, `990822` und `990950` behalten das konkrete vollständige Balter-Angebot `990313`.
- `990888` hat danach kein vollständiges Angebot mehr. Der Beitrag wird korrekt als `feed_gap` geführt und verwendet die bereits vorhandene Produktfamilie `hab-ai-wlan-video-tuerklingel`. Keine neue Produktfamilie, kein neuer Importweg.
- Das falsche Produkt `990318` ist in keiner der korrigierten Produktauswahlen mehr enthalten.

Korrigierte Zahlen:
- 149 Artikel, 149/149 Titelgleichheit.
- 15 Artikel mit konkreten Angeboten, 21 konkrete Produktverweise.
- 65 Artikel mit erfasstem Produktbedarf.
- Status: 15 `prepared`, 63 `feed_gap`, 71 `not_commercial`.
- 61 bestehende Produktfamilien mit 71 Artikelverknüpfungen.

### 12.4 Original-PHP-Artikelauswahl nach Korrektur

Der originale Artikel-Auswahlpfad `PPAR_Article_Plans_Trait::hab_semantic_candidates_for_article` wurde lokal mit Testkampagnen ausgeführt:

- **8/8 Prüfungen bestanden.**
- Das falsche Produkt `990318` wird keinem der sechs betroffenen Artikel mehr zugeordnet.
- Die fünf passenden Balter-Auswahlen und die Siedle-Auswahl bleiben erhalten.
- Der WLAN-Beitrag kann ein künftig vollständiges Produkt über seine bereits vorhandene, spezifische Produktfamilie erhalten.
- Die sechs zuvor beanstandeten alten generischen Zuordnungen erzeugen in dieser Artikelauswahl keine Produktkandidaten.

Das ist ein lokaler PHP-Test mit nachgebildeten Kampagnen und kleinem Katalog, kein echter WordPress-Lauf und kein Nachweis der Händlerfreigabe oder Frontend-Ausgabe.

### 12.5 Dauerhafte Ablage und Freigabestatus

- Vollständiger Korrektur- und Prüfpack in der persönlichen Library: `/hab und bewahr/HAB-RC58-KORREKTUR-UND-PRUEFUNG-20261205.zip`.
- Korrekturdatensatz und Testprüfer liegen zusätzlich im GitHub-Testzweig `test/hab-productmatch-20261204`.
- Quellprüfsummen: RC58-ZIP `37d894dd4061c39da85cd3f785aecd601033e8e9524db8b7c27f555f6b4fd7c7`; ursprüngliches Entscheidungsmanifest `356679a8ea5a624df7b824a04dd643dc4ee8d0585ff600a5b452031faa925b88`; korrigierter Kandidat `773686377955157e3d94d2d7745138706160edf8f7134dfaf8a9414f80149dc9`.
- Die frühere 29/29-Bestandsprüfung bleibt nur eine Prüfung der gespeicherten Bestandszahlen und Sperrregeln; sie ist kein Produktmatching-Nachweis.
- Die 11 Fehlzuordnungen im Feedmatcher sind der aktuelle Hauptblocker. Der neue Korrekturkandidat ist **nicht** installiert.
- Kein iPN-Livefeed abgerufen. Keine WordPress-Schreiboperation. Kein Produktivplugin geändert. K0 und K-Multi unverändert.

**Nächster Schritt:** Die echten iPN-Feedfelder über den vorhandenen RC58-Abruf einmalig auf einer Testumgebung auslesen. Danach müssen die nachgewiesenen Fehltypen im bestehenden Matcher sicher ausgeschlossen oder die Artikelausgabe auf belegte Artikelentscheidungen begrenzt werden. Erst danach erneuter Ende-zu-Ende-Test. Keine Freigabe vorher.

### 12.6 Abschlusskontrolle des Korrekturpakets

- Lokaler Prüflauf des gespeicherten Korrekturdatensatzes: **14/14 Prüfungen bestanden**.
- Originaler PHP-Feedmatcher-Replay: **11 falsche Zuordnungen in 29 Fällen**.
- Originaler PHP-Artikelauswahl-Replay nach Korrektur: **8/8 Prüfungen bestanden**.
- Beide Original-PHP-Dateien bestanden `php -l`; das Korrektur-ZIP bestand den vollständigen ZIP-Integritätstest.
- Paket in der Library: `/hab und bewahr/HAB-RC58-KORREKTUR-UND-PRUEFUNG-20261205.zip`.
- Paket-SHA256: `7a94c48d280d3dc460c62ebd5f50017a4c5fd7a86d01a580a73969c573818cba`.
- GitHub-Testdateien und Korrekturdatensatz liegen im Testzweig. **Für die neu hinzugefügten API-Commits ist kein neuer GitHub-Actions-Lauf nachgewiesen**; der ältere Lauf 47500270743 ist ausschließlich der frühere Bestandsaudit und darf nicht als Lauf dieser Korrektur ausgegeben werden.


## 13. Abgleich der 21 Produktauswahlen mit echten WordPress-Überschriften – 05.12.2026

Ein zusätzlicher MINI-Export vom 04.12.2026 enthält für die betroffenen WordPress-Beiträge Titel, Kategorien und Überschriften. Der vollständige Artikeltext und ein Inhaltsfingerabdruck sind darin nicht enthalten.

- 15 Artikel aus dem korrigierten RC58-Manifest geprüft.
- 21 konkrete Artikel-/Produktpaare geprüft.
- Alle 21 Produkt-IDs und Titel stimmen exakt mit vorhandenen idealo-Kampagnen überein.
- 11 vorläufige Kandidaten, 10 zurückgehaltene Fälle.
- Alle Kandidaten bleiben ausdrücklich ohne Live-Freigabe; die tatsächlichen iPN-Rohfelder und Händlerlinks fehlen weiterhin.

### Neuer Fehlerfund: Siedle A 180-21 S (Produkt 990314)

Das Herstellerdatenblatt beschreibt A 180-21 S als Video-Innenstation. Die idealo-Produktdaten nennen ebenfalls Produkttyp Video-Innenstation und Lieferumfang Video-Inneneinheit:
- Hersteller: https://www.siedle.com/doc/de/de/did.93653/A-180-21-S_210006508_Datenblatt_AT--de.pdf
- idealo: https://www.idealo.de/preisvergleich/OffersOfProduct/202165600_-a-180-21-s-ip-video-tuersprechanlage-siedle.html

Damit ist das Angebot keine vollständige Türsprechanlage. Es wird nicht mehr als Komplettsystem freigegeben. Der Siedle-Beitrag 990714 bleibt ebenfalls gesperrt, bis der vollständige Artikel belegt, dass eine Innenstation als einzelne Komponente empfohlen wird.

Weitere Fälle bleiben bewusst zurückgestellt:
- 990711: Vergleichsartikel; nur ein vollständiger Systemkandidat übrig, deshalb kein belastbarer Vergleichssatz.
- 990886: erklärender FAQ-Artikel, Kaufabsicht nicht belegt.
- 990899: Grothe-Zweifamilienangebot für Mehrfamilienhausartikel unklar; Balter-3-Familienangebot ist der bessere Kandidat.
- 990902: Rechtsfrage zur Kameraattrappe, Kaufabsicht nicht belegt.
- 990966: Testsieger-Aussage ohne unabhängigen Testnachweis.
- 991135: allgemeiner Einbruchschutz, einzelnes Alarmsystem als Produktempfehlung nicht ausreichend begründet.

### Erweiterter Original-PHP-Artikelauswahl-Replay

Der bestehende Original-PHP-Auswahlpfad wurde mit einem vorsichtigen Kandidatenmanifest erneut lokal ausgeführt:
- 15 Artikel, 11 vorläufige Kandidaten, 10 zurückgehaltene Paare.
- **12/12 lokale Prüfungen bestanden.**
- Siedle-Innenstation 990314 und Philips-Außeneinheit 990318 werden nicht automatisch ausgewählt.
- Unvollständige Vergleichssets, erklärende/rechtliche Beiträge und unbelegte Testsieger-Aussagen bleiben ohne Produktkarte.
- Die exakten 11 Kandidaten werden an die Original-PHP-Auswahl übergeben; sie bleiben dennoch nur Kandidaten, nicht Live-Freigaben.

Der 12/12-Replay ist ein lokaler Test mit Original-PHP-Dateien und einem geprüften Kandidatenmanifest. Er ist **kein** WordPress-Live-Test und kein GitHub-Actions-Lauf.

### GitHub-Prüflauf und Artefakt

Der GitHub-Actions-Lauf **47503594666** hat die folgenden drei Prüfprogramme erfolgreich ausgeführt:
- Bestandsaudit: **29/29**
- RC58-Korrekturdatensatz: **14/14**
- Artikel-/Produkt-Überschriftenaudit: **14/14**

Laufprotokoll: https://github.com/hallo-netizen/k0-multiportal/actions/runs/47503594666  
Artefakt: `HAB-BESTAND-RC58-AUDIT-20261205`, 90 Tage aufbewahrt.

Das Artefakt enthält die drei maschinenlesbaren Prüfberichte. Der lokale PHP-Replay 12/12 liegt separat im Korrekturpaket in der Library.

### Freigabegrenze bleibt unverändert

Kein iPN-Livefeed abgerufen. Keine WordPress-Schreiboperation. Kein Produktivplugin geändert. K0, K-Multi und MINI unverändert. Kein Plugin-Release.


## 14. Vorhandenen iPN-Remote-Import und fehlenden automatischen Ergebnisrückweg geprüft – 05.12.2026

Der Original-RC58-Code enthält bereits einen offiziellen iPN-Remote-Export für die Hab-Werbefläche 568944. Er nutzt den gespeicherten API-Key und die ausgewählte Feed-ID, lädt serverseitig CSV/GZIP und verlangt die originalen Feedfelder:
- id, product_title, product_deeplink
- ean, gtins_product, asins_product
- main_category, sub_category, brand_name
- image_url oder image_url_1

Der bestehende Auto-Refresh ist bereits auf zwölf Stunden ausgelegt. ETag/Last-Modified und ein Lauf-Lock verhindern unnötige erneute Vollfeed-Downloads bzw. parallele Vollfeed-Läufe. **Kein zweiter Feedjob und kein neuer Importer sind erforderlich.**

Nicht live nachgewiesen: aktuelle API-Zugangsdaten/Feed-ID in WordPress, tatsächliche Feedzeilen und Händlerlinks. Ein echter iPN-Download wurde nicht gestartet.

**Zusätzlicher Zielvertragsblocker:** RC58 übernimmt das ChatGPT-Entscheidungsmanifest derzeit über einen manuellen Administrator-JSON-Upload. Das ist keine automatische Rückübernahme und widerspricht dem Ziel „kein zusätzlicher manueller Import“. Der sichere Rückweg aus dem privaten GitHub-/ChatGPT-Work-Auftrag nach WordPress muss separat nachgewiesen werden. Kein manueller Upload als Dauerlösung.


## 15. Korrigierter Intent-Audit und finale Kandidatenbegrenzung – 05.12.2026

Die erste Bewertung 11 Kandidaten/10 Holds wurde mit sieben vorhandenen redaktionellen Intent-Angaben aus der Texterstellung-Diagnose 0.4.31.43 ergänzt. Der Artikeltext selbst fehlt weiterhin.

Aktueller Stand:
- 15 Artikel, 21 konkrete Produktpaare.
- **10 vorläufige Kandidaten, 11 zurückgehaltene Fälle.**
- 16/16 lokale Prüfungen im Überschriften-/Intent-Audit bestanden.
- 13/13 lokale Prüfungen im Original-PHP-Artikelauswahl-Replay bestanden.
- Der Beitrag 990712 (einzelne Kamera-Türklingel) wird zurückgehalten: Der Produktkandidat 990313 ist als Video-Türsprechanlagen-System benannt; die Gleichwertigkeit ist nicht belegt.
- Der Siedle-Kandidat 990314 bleibt zurückgehalten, weil er nur eine Video-Innenstation ist.
- Die zehn Kandidaten sind weiterhin keine Live-Freigaben.

Die GitHub-Actions-Läufe 47504230739 und 47504251291 scheiterten an einem falschen Pfad im aktualisierten Prüfsystem, nicht an der Produktzuordnung. Der Pfad wurde in Commit 5e6df67ef03907ce88bfa3b7b6845c7306c75b16 korrigiert. Ein erfolgreicher GitHub-Actions-Lauf mit dem neuen 16/16-Prüfer ist noch nicht nachgewiesen. Der frühere Lauf 47503594666 gilt für die ältere 14/14-Version.

## 16. Klarstellung zur Beitragsart Produktvergleich

Der Hab-MINI-Export vom 04.12. enthält bei einem Produktvergleichsauftrag bereits das Feld product_package mit requested_article_type=Produktvergleich und konkreten Modell-IDs. Die separate Texterstellung-Diagnose vom 30.11. listet die K0-freigegebenen Artikeltypen jedoch nur als FAQ, Beratung, Vergleich, Anleitung und Bericht. Deshalb ist die vollständige Verarbeitung der Beitragsart Produktvergleich noch nicht Ende-zu-Ende nachgewiesen. Nicht mit der normalen Artikel-Produkt-Zuordnung vermischen.


## 17. RC58-Ereignisse und WordPress-Rückweg im Originalcode geprüft – 05.12.2026

- Nach einem normalen WordPress-Beitragsspeichern läuft bereits der Hook save_post_post → handle_article_plan_post_save. Er baut den gespeicherten Artikelplan, startet aber keine ChatGPT-Aufgabe.
- Nach neuen/aktualisierten idealo-Kampagnen wird article_plan_bump_campaign_revision aufgerufen. Das aktualisiert die bestehenden Artikelpläne, startet aber keine ChatGPT-Aufgabe.
- Das semantische Manifest wird derzeit ausschließlich über admin_post_ppar_hab_semantic_import per manuellem Administrator-JSON-Upload geschrieben.
- Es gibt keine REST-Route und keine GitHub-Anbindung für dieses Manifest. Die vorhandenen REST-Routen im RC58-Code betreffen eBay und werden nicht zweckentfremdet.
- Der manuelle Import verlangt den vollständigen bisherigen Artikelbestand und baut alle enthaltenen Artikelpläne neu auf. Für den Zielbetrieb braucht es einen authentifizierten, idempotenten Rückweg, der nur geänderte Artikelpläne neu aufbaut.
- Neue Artikel werden erst nach dem normalen MINI/K-Multi-Import anhand ihrer echten WordPress-ID zugeordnet. Kein neues MINI-Feld, kein pool_key und keine zusätzliche MINI-Datei nötig.
- Der bestehende iPN-Remote-Feed bleibt beim Zwölf-Stunden-Zeitplan. Kein zweiter Feedjob.

Zentraler Vorschlag: https://github.com/hallo-netizen/affiliate-pferdeportal/blob/campus/produktvergleich-universal-20261202/protocol/PROJECT_MEMORY/KONZEPTENTWICKLUNG/ARTIKEL_PRODUKTZUORDNUNG/TECHNISCHER_MINIMALBRUECKENPLAN.md

Dieser Brückenplan ist nur dokumentiert. Keine REST-Route, kein GitHub-Callback und keine WordPress-Schreiboperation wurden implementiert.


## 18. Endgültiger GitHub-Prüflauf der aktualisierten Version – 05.12.2026

Der korrigierte Prüferpfad wurde auf dem Testzweig erneut ausgeführt. Der aktuelle Lauf ist erfolgreich:

- GitHub Actions: **47505160986 – success**
- Bestandsaudit: **29/29**
- RC58-Korrekturdatensatz: **14/14**
- Artikel-/Produkt-Überschriften- und Intent-Audit: **16/16**
- 21 konkrete Produktpaare: **10 vorläufige Kandidaten, 11 zurückgehalten**
- Artefakt: `HAB-BESTAND-RC58-AUDIT-20261205`, Aufbewahrung bis 05.03.2027 (90 Tage).

Laufprotokoll: https://github.com/hallo-netizen/k0-multiportal/actions/runs/47505160986

Die vorherigen Fehlerläufe 47504230739, 47504251291 und 47505105108 waren Testskript-/Fixture-Pfadfehler. Der Pfad wurde korrigiert; der neue Lauf beweist die aktualisierte 16/16-Fassung.

Zusätzlicher lokaler Original-PHP-Artikelauswahl-Replay: **13/13 PASS**. Dieser PHP-Replay ist nicht Teil des GitHub-Actions-Laufs. Er ist ebenfalls kein Live-WordPress-Test.

**Freigabe bleibt NO-GO:** Kein echter iPN-Livefeed, kein WordPress-Schreibzugriff, kein Produktivplugin geändert, kein K0-/K-Multi-/MINI-Umbau.

## 19. Umsetzung: genau ein vorhandener MINI-Reimport – 05.12.2026

**Verbindliche Architektur:** Nutzer fordert seit Beginn einen EINZIGEN MINI-Reimport während der bereits stattfindenden Texterstellung. Der vorher vorgeschlagene zweite Affiliate-JSON-Upload und GitHub-/WordPress-Rückweg wurden verworfen. Ein neuer Fachbearbeiter, neues K0/K-Multi, anderer Dateitransport und eine zweite Entscheidung sind nicht erlaubt.

### Tatsächlich erstellter Teststand
- Bestehendes Hab-Texterstellungplugin 0.4.31.46 → isolierte Testversion 0.4.31.47-MINI-TEST. Im Originalpaket wurden **nur** `texterstellung.php` und der Versionskopf verändert; alle übrigen **92 Dateien blieben byteidentisch**.
- Bestehendes Hab-Affiliateplugin 0.1.55-rc58 → isolierte Testversion 0.1.55-rc59-MINI-TEST. Nur `affiliate-portal-router.php` und `includes/trait-ppar-article-plans.php` sowie der Versionskopf wurden geändert; die übrigen **35 Dateien blieben byteidentisch**.
- Texterstellung exportiert eine kleine, lesende Übersicht vorhandener aktiver Affiliate-Produkte (ID, Titel, Quelle und wenige Eigenschaften); keine zusätzliche Anbieterabfrage, kein neues Bilder-/Linkarchiv.
- Das ohnehin bestehende MINI-EDITORIAL entscheidet einmalig, welches vorhandene konkrete Produkt zu neuem oder vorhandenem Artikel passt; die ursprünglichen Stufen CATEGORY → EDITORIAL → TITLE bleiben unverändert.
- Derselbe bereits vorgesehene signierte MINI_SINGLE_FILE_REIMPORT_V1 erhält `product_choices` für neue Themen und `existing_article_products` für vorhandene Beiträge.
- WordPress speichert beides im selben bisherigen MINI-Reimport. Neue Artikel behalten die Produktwahl bis zur originalen Artikelimport-Zuordnung (post_id). Keine Änderung der fünf K-Multi-Metadatenfelder.
- Die Affiliate-Zentrale übernimmt die bereits gespeicherten konkreten Produkt-IDs, ohne neue semantische Prüfung; originaler Anbieter-/Affiliate-Link- und Qualitätsschutz bleibt maßgeblich. Unpassende Fälle ohne Karte.

### Tatsächlich ausgeführte Tests
- **23/23** bestehende Original-Hab-PHP-Prüfungen mit unverändertem MINI-/K-Multi-Metadatenweg bestanden.
- **35/35** neue lokale PHP-Integrationsprüfungen bestanden: vorhandener Beitrag, drei neue Themen, Wiederholung ohne Duplikate, Sperre fremder Produkt-IDs, falscher Artikeltitel, eingefrorene Entscheidung, Nicht-Kaufabsicht, unklarer Siedle-Fall, Anzeige nur der gespeicherten Produkt-ID.
- PHP-Syntaxprüfung aller **84 Dateien** der Texterstellung-Testversion und **25 Dateien** der Affiliate-Testversion bestanden.
- In `aje89/pbone-affiliate-prompts`, separater Branch `test/mini-eindatei-produkte-20261205`, ist die Original-Owner-Sperre im selben EDITORIAL-Schritt erweitert. GitHub-Lauf **47507772948 erfolgreich, 34+24 = 58/58 Tests**. Link: https://github.com/aje89/pbone-affiliate-prompts/actions/runs/47507772948
- In `hallo-netizen/affiliate-pferdeportal`, separater Branch `test/mini-single-products-20261205`, ist der tatsächlich festgehaltene Original-MINI-Freigabecode erweitert. GitHub-Lauf **47507885804 erfolgreich, 37/37 Tests**. Link: https://github.com/hallo-netizen/affiliate-pferdeportal/actions/runs/47507885804
- Die beiden GitHub-Testbranches enthalten nur Programmcode und synthetische Proben, keine echten privaten WordPress-Exportdaten.
- Die Benutzer-Live-Seite und originale Produktivbranches wurden nicht verändert; K0 und K-Multi unverändert.

### Archivierte Testpakete
- Library: `/hab und bewahr/Produktzuordnung/HAB_MINI_EINDATEI_PRODUKTZUORDNUNG_TESTPAKET_20261205.zip`
- Paket-SHA256: `58be2a4be4585ecea9a6ef0b4ca4f1152c7ad63d196361e3ccfd99cd5ffb4a6f`
- Enthält zwei komplette testbare WordPress-Plugin-ZIPs, ein README und den Prüfbericht mit GitHub-Belegen; keine privaten 9,94-MB-MINI-Exporte.
- `/hab und bewahr/Produktzuordnung/NACHWEIS_MINI_EINDATEI_20261205.json`: maschinenlesbarer Nachweis.

### Unvermeidbare reale Abschlussprüfung
**Status: Testplugins vollständig gebaut und lokal/in GitHub geprüft; WordPress-Livetest OFFEN.** Eine echte Testinstallation der zwei Testplugins und ein vollständiger Benutzer-Reimport mit sichtbarer Produktkarte und echtem freigegebenem Affiliate-Link sind noch nicht ausgeführt. Keine Freigabe zur produktiven Installation. Die vorhandene Benutzer-WordPress-Umgebung ist hier nicht authentifiziert verbunden; kein realer Import darf behauptet werden.

**KISS-Regel bleibt:** Kein zweiter JSON-Import, keine neue KI-Entscheidungsstelle, kein zusätzlicher Zeitplan, keine zweite technische Prüfstation. Weitere Entscheidungen nur beim zuständigen MINI-EDITORIAL; vorhandene gültige Produkte/Fakten wiederverwenden.

### 19.1 Abschließende Kombinationsprüfung – 05.12.2026

Nach der ersten erfolgreichen Original-MINI-Owner-Prüfung wurde zusätzlich die **gesamte Verbindung vom Original-Owner bis zur wirklich freigegebenen EINEN MINI-Importdatei** auf GitHub getestet.

- Neue GitHub-Actions-Laufnummer **47508060063**, Status **success**.
- 34/34 ursprüngliche technische MINI-Gate- und Ein-Datei-Tests erfolgreich.
- 25/25 Original-Owner- und Identitätsprüfungen erfolgreich (darunter neuer vollständiger Owner→gepinntes Freigabeskript→eine signierte MINI-Datei).
- **Zusammen 59/59**, keine zusätzlichen Stufen, keine zweite Importdatei.
- GitHub-Beleg: https://github.com/aje89/pbone-affiliate-prompts/actions/runs/47508060063
- Der Original-Freigabecode besteht separat 37/37: https://github.com/hallo-netizen/affiliate-pferdeportal/actions/runs/47507885804.
- Die beiden WordPress-PHP-Simulationen bleiben 23/23 und 35/35.
- Das Testpaket in der Library wurde mit der neuesten CI-Laufnummer aktualisiert. Aktueller SHA256: `3c13f533ea3cfb861ebea25870f116494a320c76af8d4f2f3320764d7ec44bcc`.

**Abnahme:** Isolierte vollständige Ein-Datei-Strecke geprüft; keine echte WordPress-Installation durchgeführt, keine Produktivfreigabe. Die GitHub-Testläufe enthalten keine privaten WordPress-Originalexporte.
