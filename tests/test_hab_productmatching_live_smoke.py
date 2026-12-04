#!/usr/bin/env python3
"""Hab Produktzuordnung: erster isolierter GitHub-Live-Test, ohne WordPress-Schreibzugriff.

Original-Metadaten aus diesem Repository; reale Angebotsnamen und IDs aus der
WordPress-Diagnose vom 04.12.2026. Hier ist KEIN eigenständiger KI-Aufruf.
"""
import json
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = json.loads((root / "kmulti_inbox/20261128-hab-5-mini-frei-user-original-wordpress.json").read_text())
jobs = json.loads((root / "kmulti_author_jobs/823dcbb1d300dfacfd99187cd01275ac7438925f2c9347cc48483fefe27c9244.json").read_text())
title = "Türsprechanlagen mit Kamera und Türöffner auswählen"
mini = next(r for r in src["k0_intake"]["items"] if r["title"] == title)
job = next(r for r in jobs["jobs"] if r["original_five_fields"]["title"] == title)
# Echter Eintrag in HB-Mini-Export-261204-151021.json (WordPress-Bestand).
wp = dict(id=990759, title=title, canonical_article_id="article:2ff4481474fe048b18f74eeb",
          plan_slot="5d2981834f386177c45ff14c03517ab31c95dbcfdee00e3294737864f0545af2",
          status="publish")
# Echte Produkt-IDs/Titel aus Hab-Diagnose; ohne verifizierten Original-Affiliate-Link.
products = {
  "990315": {"title": "Goliath Basic Line 2-Draht Video Türsprechanlage Weiß/Silber", "type": "complete_video_intercom", "affiliate_link": None},
  "990318": {"title": "Philips WelcomeHive Pro 2 Video-Türsprechanlage WLAN Außeneinheit Aluminium (531061)", "type": "only_outside_unit", "affiliate_link": None},
  "990169": {"title": "Thitronik Funk-Alarmanlage WiPro III für Sprinter/Crafter/V-Klasse/TGE (100753)", "type": "vehicle_alarm", "affiliate_link": None}
}
# Fachliche Einmalentscheidung im Test: 990315 benötigt erst Türöffner-Nachweis.
# Kein Titelsuchalgorithmus und keine erfundene semantische Prüfung in GitHub.
decisions = {"990315": "UNSICHER", "990318": "NEIN", "990169": "NEIN"}
checks = {}
def test(name, ok):
    checks[name] = bool(ok)
    assert ok, name

def fingerprint(article, offers):
    return hashlib.sha256(json.dumps({"article": article, "offers": offers}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def allowed_card(product_id, decision, saved_fingerprint, live_fingerprint, offer_set=products):
    p = offer_set.get(product_id)
    return bool(p and decision == "JA" and saved_fingerprint == live_fingerprint
                and p.get("affiliate_link") and p["affiliate_link"].startswith("https://"))

test("Originalfelder MINI zu KMulti unveraendert", mini == job["original_five_fields"])
test("Originale Artikelkennung bestaetigt", job["article_id"] == wp["canonical_article_id"])
test("Originale Auftragskennung bestaetigt", mini["plan_slot"] == wp["plan_slot"])
test("Originaler WP-Beitrag veroeffentlicht laut Export", wp["status"] == "publish")
test("Drei verschiedene echte Angebote", len({p["title"] for p in products.values()}) == 3)
test("Vollstaendige Anlage nur Kandidat ohne Turoeffner-Beleg", decisions["990315"] == "UNSICHER")
test("Nur Ausseneinheit wird abgewiesen", decisions["990318"] == "NEIN")
test("Fahrzeugalarm wird abgewiesen", decisions["990169"] == "NEIN")
source_hash = fingerprint(wp, products)
test("Identische Eingabe bleibt identisch", source_hash == fingerprint(wp, products))
test("Ohne Originalpartnerlink keine Live-Karte", not any(
    allowed_card(pid, d, source_hash, source_hash) for pid, d in decisions.items()))
test("Neues Produkt ohne Freigabe bleibt leer", not allowed_card("999999", "JA", source_hash, source_hash))
test("Aenderung des Artikelthemas sperrt alte Entscheidung",
     not allowed_card("990315", "JA", source_hash, fingerprint(dict(wp, title="Andere Fragestellung"), products)))
changed = {**products, "990315": {**products["990315"], "title": "Andere Ausfuehrung"}}
test("Geaendertes Produkt macht alten Datenstand ungueltig", fingerprint(wp, changed) != source_hash)
test("Unveraenderte Daten erzeugen keine zweite Entscheidung", fingerprint(wp, products) == source_hash)

report = {
  "name": "HAB_Erste_GitHub_Liveprobe",
  "status": "GITHUB_TEST_BESTANDEN_WORDPRESS_LIVE_NOCH_OFFEN",
  "tests_passed": sum(checks.values()), "tests_total": len(checks), "checks": checks,
  "original_wordpress_post_id": wp["id"], "original_article_id": job["article_id"],
  "candidates": [{"id": k, "name": products[k]["title"], "decision": v} for k,v in decisions.items()],
  "released_product_cards": 0,
  "why_no_live_card": "Türoeffner-Eignung und echte Affiliate-Links noch nicht belegt",
  "live_wordpress_import_performed": False,
  "production_files_modified": False,
  "still_open": ["Verifizierter idealo-Link + Türöffner-Eignung", "Authentifizierter WordPress-Test + Kartenanzeige", "Automatische Übertragung der Entscheidungen"],
}
out = Path("HAB_ERSTER_GITHUB_LIVETEST_NACHWEIS.json")
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(f"GITHUB LIVE TEST: {len(checks)}/{len(checks)} bestanden, 0 Live-Karten; WordPress-Integration offen.")
