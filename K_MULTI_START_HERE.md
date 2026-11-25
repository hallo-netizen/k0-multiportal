# K-Multi START — eigener zentraler Eingang (NICHT K0)

## HARD RULE – Gesamtworkflow, keine Einzelprüfungs-Baustellen (25.11.2026)

- **AUSSCHLIESSLICH den vollständigen bestehenden Original-K-Multi-Ablauf bearbeiten und im echten GitHub-Gesamtlauf nachweisen.** Keine isolierten Fachregel-, LanguageTool- oder Einzelprüfungs-Patches, keine Ersatzworkflows, keine neuen Doppelentscheidungen und keine Freigabe nur wegen grüner Teilschritte.
- **ChatGPT im aktiven Chat recherchiert, schreibt und korrigiert. GitHub organisiert und prüft.** GitHub soll nicht eigenständig KI-Texte erzeugen und benötigt keinen Schreibmodell-API-Schlüssel. Der Original-K0 darf ausschließlich zum Verständnis gelesen werden: keine Kopie, kein Aufruf, keine Verbindung und keine Änderung.
- **Eine Kette ohne Neustart des WordPress-Auftrags:** Originaldatei → dauerhaft gespeicherter Rechercheauftrag `kmulti_research_orders/<batch>.json` → Recherche des Chats unter `kmulti_research_requests/<batch>.json` → vorhandener Quellenbesitzer → dauerhaft gespeicherter Autorenauftrag `kmulti_author_jobs/<batch>.json` mit Originalbelegen → Manuskript/Korrektur durch Chat unter `kmulti_author_drafts/<batch>.json` → bestehende Autoren-/Sprach-/Gesamtprüf-/Freigabestation → exakt eine verifizierte WordPress-Datei im Chat.
- Fehlende Chat-Eingaben sind **gespeicherte Arbeitsstände**, keine zu vertuschenden technischen Erfolgsbelege. Bereits getroffene Portal-/Titel-/Typ-/Kategorieentscheidungen bleiben unverändert; Originalartikel-IDs werden nicht neu entschieden. Fehler gehen ausschließlich an den vorhandenen zuständigen Bearbeiter zurück. Keine vorgetäuschten Reparaturen.
- **K0-Gleichlauf ohne Doppelprüfung:** Nur die bestehenden tatsächlichen QA-Befunde aller zuständigen Stationen entscheiden, ob die WordPress-Datei geschrieben werden darf. Kein zusätzlicher Signierschlüssel, kein zusätzliches Zertifikat und kein zweiter Redaktionsprüfer. Fehlende oder negative Originalprüfergebnisse blockieren weiterhin. Reparaturen gehen an denselben Originalbearbeiter zurück.
- **Abnahmekriterium ist ausschließlich der reale durchgehende Lauf mit echter WordPress-Datei** plus vollständigem Prüfbeleg. Bis dahin ehrlich `NICHT VOLLSTÄNDIG BETRIEBSBEREIT` melden, niemals nur eine grüne Einzelprüfung als Erfolg.

**Echte Gesamtbelege vom 25.11.2026 (vor Entfernung der zusätzlichen Signaturpflicht):**
- [Echter Upload ohne Recherche: Auftrag dauerhaft gespeichert, Originalworkflow sauber `success` mit Forschungsrücklauf](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45586753412).
- [Echter Forschungsrücklauf: vorhandene Recherche + Chat-Manuskripte angenommen, echte Sprachprüfung bestanden; Original-Endfreigabe verweigert mangels echtem QA-Zertifikat und Vertrauensschlüssel](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45586872768).
- **Nicht erreicht:** vollständig ausgeführte eigene Hab-Gesamtqualitätsprüfung und verifizierte WordPress-Enddatei. Eine zusätzliche Signatur gehört nicht zum neuen Zielvertrag und wird nicht mehr verlangt. Die fehlenden echten Prüfergebnisse bleiben offen.
- **Echter Gesamtregressionstest nach K0-KISS-Vereinfachung:** [K-Multi Original-Gesamtlauf 45588680532](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45588680532): WP-Eingang erfolgreich, eingefrorene amtliche Recherche **wiederverwendet, kein zweiter Abruf** (`KMULTI_EXISTING_RESEARCH_RECEIPT_REUSED_ONCE_NO_REPEAT_RESEARCH`), alle 3 vorhandenen Manuskripte angenommen, LanguageTool 6.8 für alle 3 PASS mit je 0 Fehlern; bestehender Gesamt-QA-Besitzer erzeugt den ehrlich **unvollständigen** Rücklauf (pro Artikel 53 noch nicht ausgeführte HARD-Regeln plus 7 weitere, unabhängige Sachfreigabe fehlt). Die bestehende WordPress-Abschlussstation verweigert daher **korrekt mit `EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED`**. **Nicht mehr** mit Signatur/Schlüssel-Fehler. Keine WordPress-Datei, keine erfundene Freigabe, K0 unverändert.
- **Bestehende Gesamt-Regressionsketten nach Änderung:** [Hab Gesamtprüfung erfolgreich](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45588614535) und [Hobby bestehender QA-Probelauf erfolgreich](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45588614361). Das sind keine Nachweise für die fehlende echte Hab-Gesamtfreigabe; Einzelregelentwicklung bleibt ausdrücklich verboten.


## Ganzheitlicher Arbeitsstand – 25.11.2026, verbindlich

- **KISS und Isolation tatsächlich umgesetzt:** Aus dem eigenen K-Multi-Repository wurden 73 tote historische Kopien eines fremden Text-Engines entfernt (583.278 Bytes). Die aktiven Laufzeitdateien enthalten keine Verweise auf diese Kopien und keine überflüssigen alten Laufzeit-Flaggen. Das externe WordPress-Uploadformat mit `k0_intake` und `WP_K0_*` bleibt **ausschließlich als unverändertes Eingabeformat** erhalten; es ist **kein** Aufruf der alten Textmaschine. Das Referenz-Repository blieb unangetastet.
- **Reparatur statt verlorener Laufdaten:** Der bestehende K-Multi-Schreibowner und die Sprachprüfung speichern Rückgaben an denselben Chat-Autor dauerhaft unter `kmulti_author_repairs/<batch>.json`; feste Beispielrevision aus dem laufenden Originalweg entfernt. Der **bestehende** QA-Owner speichert noch offene Belege unter `kmulti_qa_owner_repairs/<batch>.json`. Neue Prüfbesitzer, Doppelentscheidungen oder Ersatzstrecken wurden dafür nicht angelegt. Der Rücklauf bei absichtlich fehlerhaftem Manuskript wurde in diesem Durchgang **nicht** live erzwungen; deshalb keine entsprechende Erfolgsmeldung.
- **Bestehende Gesamttests bestanden:** [Hobbydepot: alle fünf Beitragstypen](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45590216177) und [Hab & Bewahr: Prüf- und Originalkette nach Entfernen der Alt-Kopien](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45590435936). Diese grünen Testläufe ersetzen **keinen** WordPress-Gesamtnachweis.
- **Echter Drei-Artikel-Gesamtlauf:** [Actions 45590492891](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45590492891): Originaldatei/Portalzuordnung PASS; bereits eingefrorene echte Recherche **nicht erneut abgerufen**; Autorenvorbereitung und alle drei Originalmanuskripte PASS; LanguageTool 6.8 alle drei PASS, jeweils **0** offene Fehler; 57 von 110 HARD-Regeln je Artikel belegt, 53 weitere nicht ausgeführt; 7 nicht ausgeführte Zielregeln. Der originale QA-Owner hat 180 offene Regelbefunde für 3 Artikel auf 14 vorhandene Zuständigkeiten gruppiert und dauerhaft abgelegt. Keine neue Fachentscheidung und keine falsche Freigabe.
- **Verbleibende echte Sperre:** Die vorhandene Abschlussstelle meldet `EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED`; deshalb **keine verifizierte WordPress-Datei**. Die sachliche Quellenfreigabe und die fehlenden tatsächlichen Prüfbelege müssen von ihren **bestehenden** Ownern nachgeliefert werden. Einzelregel-Bastelei, neue Signatur, zusätzliche Prüfung oder eine Freigabe durch erfundene PASS-Einträge bleiben verboten.
- **Abnahme unverändert:** Ein echter neuer Originalauftrag muss Research → Chatmanuskript → vorhandene Original-QA/Reparatur → unveränderte WordPress-Ausgabe **in einem Ende-zu-Ende-Prozess** durchlaufen, mit einem Verantwortlichen pro Prüfung. Bis zu diesem Beleg lautet der Status **NICHT VOLLSTÄNDIG BETRIEBSBEREIT**.

## Original-Gesamtlauf vom 25.11.2026 – keine geschönte Dateifreigabe

- [Realer Drei-Artikel-Gesamtlauf 45592178939](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45592178939): Originaleingang, eingefrorene Recherche einmal wiederverwendet, Originalmanuskripte, Autorenstation und echte Sprachprüfung **PASS**, Sprachfehler 0/0/0.
- **Echte zusätzliche Korrektur am bestehenden Gesamtworkflow:** Der alte QA-Owner überschreibt eine später eingereichte vollständige Owner-Freigabe nicht mehr mit seinem Teilbericht. Ohne echte Freigabe wird die finale WordPress-Station nicht mehr unnötig aufgerufen; der offene Auftrag bleibt unter `kmulti_qa_owner_repairs/<batch>.json` gespeichert. Keine Doppelprüfung oder künstliche Bestätigung eingebaut.
- **Ergebnis dieses Runs:** GitHub-Workflow `success` bedeutet hier **ordnungsgemäßer Wartezustand**, nicht freigegebene Texte. `Invoke EXISTING K-Multi final owner` wurde korrekt **übersprungen**. GitHub-Artefakte enthalten nur echte Zwischenergebnisse mit **KEIN-IMPORT**; es gibt **keine** verifizierte WordPress-Datei.
- **Konkreter technischer Restblocker:** Der vorhandene native Hab-Prüfer liefert für jeden Artikel nur 57 von 110 erforderlichen HARD-Prüfbelegen. Für 53 HARD-Regeln ist kein tatsächliches Ergebnis vorhanden; die QA-Station schreibt ausdrücklich `NOT_EXECUTED`, nicht `PASS`. Zusätzlich fehlt eine tatsächliche fachliche Quellenfreigabe. Die Reparaturschleife kann inhaltliche Fehler an den zuständigen Autor zurückgeben, aber **nicht** fehlende Prüfresultate herbeizaubern. Weder vorhandene Testmuster noch bloße Regelbucheinträge sind tatsächliche Ausführung.
- **Harte Konsequenz:** Ohne dass die **vorhandenen** Original-Prüfverantwortlichen ihre echten Belege liefern, lässt sich die abschließende WordPress-Datei nicht regelkonform herstellen. Keine Erfindung, keine Freigabe durch grüne Teiltests, kein falsches Importdokument.

## K-Multi tatsächliche Ursache und Gesamtlauf – 25.11.2026

- **Keine unklare Übergabe mehr:** Der vorhandene Autorenprüfer führt 56 echte HARD-Prüfungen aus, die vorhandene Sprachprüfung liefert eine weitere. Die vorhandene QA-Zusammenführung listet für 53 zusätzliche HARD-Regeln lediglich `NOT_EXECUTED`, **ohne sie aufzurufen**. Wiederholtes Starten kann sie deshalb nicht erledigen. Diese wesentliche Ursache wurde vorher fälschlich als bloß fehlender Nachweis bezeichnet.
- **Befund im bestehenden eigenen K-Multi-Code:** Die 53 ausstehenden Regel-IDs wurden gegen 13 vorhandene K-Multi-Prüf-, Quellen- und Ausgabemodule abgeglichen. Eine Regel-ID ist ausdrücklich im nativen Code genannt, 52 nicht. Diese Textprüfung allein beweist keine Abwesenheit indirekter Implementierungen, aber die vorhandene QA-Station ruft dafür keine ausführbare Prüfroutine auf. Keine K0-Quellcodekopien verwendet.
- **KISS-Regel global korrigiert:** Sieben vom Originalkatalog als reine `TARGET`-Empfehlung klassifizierte Regeln werden nicht mehr als Pflichtfehler an den QA-Owner zurückgegeben. Nur echte `HARD`-Prüfungen sind Sperren. Kein weiterer Inhaltsprüfer, keine Regel erlassen, kein HARD-Test fingiert.
- **Echter Gesamttest:** [GitHub Actions 45595932348](https://github.com/hallo-netizen/k0-multiportal/actions/runs/45595932348), die drei ursprünglichen Hab-Manuskripte unverändert; ursprüngliche Recherche wiederverwendet, vorhandene Sprachprüfung bestanden. Der tatsächliche Original-Rücklauf wurde von 180 auf **159 ausstehende HARD-Ergebnisse** (3 Artikel mal 53) und von 14 auf **13 bestehende Verantwortliche** bereinigt. Die finale WordPress-Ausgabe bleibt bewusst gesperrt; `success` des GitHub-Jobs ist nur korrekter Wartezustand.
- **Keine falsch versprochene Fertigstellung:** Eine echte Datei kann erst erstellt werden, wenn die bislang nur gelisteten HARD-Prüfungen innerhalb ihrer bestehenden Owner tatsächlich ausführbar und bestanden sind und die fachliche Quellenfreigabe des bisherigen Owners vorliegt. Nicht möglich durch erneuten Start, beliebige Nachweisdatei, K0-Import oder Abschalten von Pflichtregeln. Diese fehlende ausführbare Prüflogik zu ergänzen wäre tatsächliche Implementierungsarbeit, keine bloße Verkabelung.

## Verbindlicher Chatbefehl

`K:multi`

Nur EIN Befehl für Hab & Bewahr, Hobby Depot und Pferdeatelier. Die *angehängte originale WordPress-JSON* ist die einzige Quelle für die Portal- und Beitragszuordnung.

## Technischer Originalweg (bestehende Stationen, kein Neubau)

- Eigenes Repository: `hallo-netizen/k0-multiportal`
- Arbeitszweig: `k0-offline-rule-bindings-20261027`
- GitHub-Eingang: `.github/workflows/kmulti-portal-auto-intake.yml`
- Einziger Upload je Auftrag: eine **neue** unveränderte Datei unter `kmulti_inbox/<eindeutiger-name>.json`.
- Der GitHub-Push startet den vorhandenen Eingang; ein reiner Chatbefehl ohne Dateiübertragung nach GitHub löst **keinen** GitHub-Actions-Lauf aus. Die betreuende Chat-Instanz muss den tatsächlichen GitHub-Eingang auslösen, nicht nur den Befehl bestätigen.
- Der bestehende Eingang `kmulti_current_upload.select_current_upload` akzeptiert genau diese eine neue Datei. Kein Archiv, kein Test-Fallback, kein zweiter Auftrag.
- `kmulti_portal_entry.verify_source` prüft die Originaldatei **einmal** und übernimmt die Website aus `word_press_order_receipt.site_host`. Die bestehende `KMULTI_PORTAL_REGISTRY.json` liefert genau einen Portal- und Beitragsregelverweis; keine Neuwahl anhand Titel oder Dateiname:
  - `hab-und-bewahr.de` → `hab_und_bewahr`
  - `hobby-depot.de` → `hobby_depot`
  - `pferde-atelier.de` → `pferdeatelier`
- Alle fünf vorhandenen Auftragsfelder und alle ursprünglichen Artikelkennungen unverändert übergeben; beliebige positive Artikelanzahl.
- Gemeinsame bestehende Faktenrecherche (einmalig, danach vorhandenen Beleg wiederverwenden) → **erst nach echtem Forschungsbeleg** das portaleigene Beitragsregelbuch → bestehende Schreib-/Reparaturstrecke → vollständige nachgewiesene Fach- und Sprachprüfung (LanguageTool 6.8) → reine Zusammenführung der vorhandenen erfolgreichen Prüfergebnisse durch die bestehende Abschlussstelle → genau **eine** WordPress-Entwurfs-JSON im Chat. Keine parallele Fachentscheidung, kein nachgelagerter Zweitprüfer.
- Original-K0 niemals starten, beschreiben, verändern oder als Ersatz verwenden. Keine neuen WP-Plugins und keine automatischen Veröffentlichungen.

## Sichtbare Ausgabe — harte Grenze

Keine Erfolgsmeldung ohne **echten vollständig durchlaufenen** Original-K-Multi-Lauf und genau die verifizierte Entwurfsdatei mit Prüfnachweisen. Falls ein vorliegender Originalauftrag nicht vollständig bearbeitet werden kann, den konkret tatsächlich nachgewiesenen Blocker nennen; keine erfundene WordPress-Datei.

**Istzustand zum Einrichten dieses Startpunkts (24.11.2026):** Die echte zentrale Portal-Weiche unterstützt alle drei Portale. Vollständige Endfreigabe ist **noch nicht** belegt; `offline_rules/OFFLINE_RULE_BINDINGS.json` enthält `production_enabled=false`. Die Erstellung dieser Startdatei ist **keine** Freigabe des Writers und darf keine bestehenden Qualitäts- oder Signatur-Sperren aufheben.

`publish_allowed=false` — unverändert.
