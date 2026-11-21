# K-Multi – Workflow-/Dateiausgabe-Sicherheitsabgleich vom 21.11.2026

**Explizite Trennung:** ausschliesslich Ablaufsicherheit; **keine** Übernahme von K0-Artikelregeln; **keine** Änderung, Ausführung oder Sperre des alten K0; **keine** neue WordPress-Pluginversion.

Verglichen wurde mit den aktuell maßgeblichen K0-Dateien auf `konzept0-portal-neutral-20261002`: `K0_CURRENT_STATE.json`, `K0_GOAL_CONTRACT.json`, `engine/k0_portal_resolver.py`, `.github/workflows/k0-writer-accept.yml`. Folgende technische Schutzmaßnahmen sind für K-Multi übertragbar:

1. **Nur der aktuelle Upload ist zuständig.** Keine früheren Daten oder Test-Fixtures als Fallback, kein Start bei Codeänderungen ohne neue Eingabedatei. **Behebungsnachweis:** K-Multi-Werkzeug `portal_auto/kmulti_current_upload.py`, GitHub-Lauf 44885605627: kein Routing, kein Downloadartefakt. GitHub-Lauf 44885710937 mit einer neuen vorhandenen WordPress-Datei: drei FAQ-Aufträge korrekt an gemeinsame Faktenstation geroutet.
2. **Originalidentität bleibt eingefroren.** Portal aus WordPress-Beleg, fünf WordPress-Auftragsfelder unverändert. Artikelart wird nur technisch auf die eigene Buchkennung verwiesen; keine neue inhaltliche Entscheidung. Die alte WordPress-Belegdatei ist nur integritätsgebunden, nicht digital vom Aussteller signiert; keine stärkere Sicherheit behaupten.
3. **Prüfbelege sind Voraussetzung, keine Dekoration.** Eigener freigegebener K-Multi-Regelbuchbeleg, Forschungs- und Autorenbeleg, tatsächlicher LanguageTool-6.8- und voller Regelprüfbeleg sowie vertrauenswürdige Fremdbestätigung müssen vorliegen. Die Transportstelle schreibt danach nur die Datei und prüft ihre technische Unversehrtheit; sie entscheidet nicht über den Artikelinhalt. 
4. **Datei wird tatsächlich erzeugt oder nicht.** Das neue zentrale Modul `hobby_trial/kmulti_safe_delivery.py` entfernt vor jeder Prüfung eine ältere Datei mit dem exakt festen Namen `KMULTI_WORDPRESS_IMPORT.json`; bei Fehler oder fehlendem echten Fremdbeleg entsteht keine Datei. Bei bestandenem Nachweis: atomar genau eine JSON-Datei mit echten, unveränderten Auftragskennungen, niemals automatisch veröffentlichen. Fehlende, manipulierte und selbst gewählte Freigabeschlüssel werden blockiert.
5. **Kein verdeckter Alternativweg.** `hobby_trial/kmulti_single_release.py` leitet seinen früheren direkten CLI-Aufruf nun zwingend an `kmulti_safe_delivery.py`; `--trusted-public-key-hex` vom Aufrufer ist kein Freigabekanal mehr. Der vertrauenswürdige öffentliche Schlüssel muss in der K-Multi-Laufumgebung konfiguriert sein. Diese Konfiguration wurde nicht als vorhanden behauptet.
6. **GitHub-Zugriff gering halten.** Die Ein-Datei-Action erhält nur `contents: read`; `checkout` speichert keine Zugriffsdaten. Das vorherige Zurückgreifen auf eine Testdatei, wenn kein frischer Upload vorliegt, wurde vollständig entfernt.

## Wirklich ausgeführte Tests

- **[Portal-Upload und Sicherheit – 33/33](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44885710937)** mit exakt einer aktuellen Datei und Portalzuordnung `hobby_depot`, drei `HOBBY_FAQ`, `WAITING_FOR_SHARED_RESEARCH_OWNER`, keine Artikelausgabe.
- **[Dateifinalisierung und Ausgabesperre – 78/78](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44885680660)** mit positiven, **nur simuliert signierten** Transporttests und echten Negativtests bei fehlender Vertrauenskonfiguration, geändertem Material, altem Output, fehlenden Regeln; keine echte Artikelfreigabe vorgetäuscht.
- **[Codeänderung ohne neuen Upload](https://github.com/hallo-netizen/k0-multiportal/actions/runs/44885605627)**: GitHub erfolgreich abgeschlossen, Routing **übersprungen**, **keine** Datei bzw. kein Run-Artefakt.

**Summe: 111/111 GitHub-Tests erfolgreich, plus Code-only-Lauf als Negativbeweis.** Das beweist die Prozesssicherheit, nicht die Fertigstellung neuer Artikel.

## Echte noch offene Grenze

Die fünf Hobbydepot-Regelbuchentwürfe sind weiterhin noch nicht produktiv freigegeben; eigener vollständiger Writer, Belegprüfung und reale LanguageTool 6.8 stehen aus. Ohne diese echten Nachweise **keine WordPress-Importdatei**; ohne neue Eingabedatei **kein Start**. Der `K0`-Workflow blieb unberührt. Für WordPress wird keine Änderung verlangt.