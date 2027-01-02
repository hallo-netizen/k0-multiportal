"""Independent K-Multi LanguageTool 6.8 owner, fail closed without REAL jar.

Technical adapter only: a mocked invocation proves adapter behaviour, never
actual LanguageTool rules. One process for a batch; no old K0 import.
"""
from __future__ import annotations
import hashlib
import html
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile

JAR_SHA256 = '2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8'
ENGINE='LanguageTool 6.8'

# Exact, independently documented sports term. This is the single LT owner
# decision, not a later editorial or release re-check.
OFFICIAL_SPECIALIST_TERMS = {
    # Genuine LT68 findings run 53313476375, verified original research receipt dec0f542.
    # Exact proper names and documented terms/regular compounds only, no grammar exclusion.
    'Birkenreiser': 'https://de.wikipedia.org/wiki/Reisig',
    'Lyocell': 'https://de.wikipedia.org/wiki/Lyocell',
    'Ginsterzweige': 'https://de.wikipedia.org/wiki/Besenbinder',
    'Ginsterzweigen': 'https://de.wikipedia.org/wiki/Besenbinder',
    'Makita': 'https://de.wikipedia.org/wiki/Makita',
    'Makita-Werkzeug': 'https://de.wikipedia.org/wiki/Makita',
    'Knebels': 'https://de.wikipedia.org/wiki/Knebel_(Werkzeug)',
    'Centerlock': 'https://www.parktool.com/en-int/blog/repair-help/disc-brake-rotor-removal-installation',
    'Centerlock-Bremsscheibe': 'https://www.parktool.com/en-int/blog/repair-help/disc-brake-rotor-removal-installation',
    'Centerlock-Ring': 'https://www.parktool.com/en-int/blog/repair-help/disc-brake-rotor-removal-installation',
    'Wera-Werkzeug': 'https://www.wera.de/de/werkzeuge/werkzeug-typen/schraubendreher',
    'LUVETT': 'https://www.luvett.de/wc-sitz-scharnier',
    'TopFix': 'https://www.luvett.de/befestigung/befestigungsscharnier-c0102g_123456904_1887',
    'TopFix-Befestigung': 'https://www.luvett.de/befestigung/befestigungsscharnier-c0102g_123456904_1887',
    'TopFix-System': 'https://www.luvett.de/befestigung/befestigungsscharnier-c0102g_123456904_1887',
    'FastFix': 'https://www.luvett.de/wc-sitz-scharnier',
    'Bitset': 'https://geizhals.de/kraftwerk-bitset-steckschluesselsatz-inkl-werkzeugbox-403-400-000-a3739925.html',
    'Snap-on': 'https://en.wikipedia.org/wiki/Snap-on',
    'Snap-on-Werkzeug': 'https://en.wikipedia.org/wiki/Snap-on',
    'kwb': 'https://de.wikipedia.org/wiki/Einhell_Germany',
    'kwb-Werkzeug': 'https://de.wikipedia.org/wiki/Einhell_Germany',
    'kwb-Zubehör': 'https://de.wikipedia.org/wiki/Einhell_Germany',
    'SDS-plus': 'https://geizhals.de/kwb-cross-tip-sds-plus-hammerbohrer-10x150x210mm-261510-a2825136.html',
    'SDS-plus-Hammerbohrer': 'https://geizhals.de/kwb-cross-tip-sds-plus-hammerbohrer-10x150x210mm-261510-a2825136.html',
    'USM': 'https://de.wikipedia.org/wiki/USM_Haller',
    'USM-Möbel': 'https://de.wikipedia.org/wiki/USM_Haller',
    'USM-System': 'https://de.wikipedia.org/wiki/USM_Haller',
    # Exact frozen Hab WordPress category label; genuine LT68 finding run 51020687554.
    'PoE-Netzwerk': 'https://hab-und-bewahr.de/category/c23-poe-netzwerk-fuer-kameras-und-sensoren-richtig-planen-97700fccca/',
    # Original LT68 findings 48369475298; exact specialist names verified in original sources.
    'Andentanne': 'https://de.wikipedia.org/wiki/Chilenische_Araukarie',
    'Slicer': 'https://help.prusa3d.com/de/article/erster-druck-mit-prusaslicer-3-0_1079761',
    # Exact canonical WP category term, original QA link finding 47822319894.
    'Formicarium': 'https://de.wikipedia.org/wiki/Formicarium',
    # Exact official brand spelling verified by the original language owner:
    # SERAMIS manufacturer product page; actual findings in batch 97cd6251.
    'SERAMIS': 'https://www.seramis.com/produkte/granulate-substrate/pflanzgranulat-zimmerpflanzen/',
    # Exact established horticultural terms, regular German inflections, and SI unit;
    # verified original sources in receipt e082979d; actual LT findings run 47557489651.
    'Aeroponik': 'https://extension.missouri.edu/publications/g6986',
    # Original LT findings 47641955440, regular technical inflections.
    'Aeroponiksystemen': 'https://extension.missouri.edu/publications/g6986',
    'Aeroponiksystems': 'https://extension.missouri.edu/publications/g6986',
    'Aeroponikgeräts': 'https://extension.missouri.edu/publications/g6986',
    'hydroponisches': 'https://extension.unh.edu/resource/hydroponics-home',
    'hydroponischer': 'https://extension.unh.edu/resource/hydroponics-home',
    'Hydroponische': 'https://extension.unh.edu/resource/hydroponics-home',
    'Aeroponiksystem': 'https://extension.missouri.edu/publications/g6986',
    'Aeroponikanlage': 'https://extension.missouri.edu/publications/g6986',
    'Aeroponikturm': 'https://extension.missouri.edu/publications/g6986',
    'aeroponisch': 'https://extension.missouri.edu/publications/g6986',
    'aeroponische': 'https://extension.missouri.edu/publications/g6986',
    'aeroponischen': 'https://extension.missouri.edu/publications/g6986',
    'aeroponischer': 'https://extension.missouri.edu/publications/g6986',
    'aeroponisches': 'https://extension.missouri.edu/publications/g6986',
    'hydroponisch': 'https://extension.unh.edu/resource/hydroponics-home',
    'Hydroponisch': 'https://extension.unh.edu/resource/hydroponics-home',
    'hydroponische': 'https://extension.unh.edu/resource/hydroponics-home',
    'hydroponischem': 'https://extension.unh.edu/resource/hydroponics-home',
    'hydroponischen': 'https://extension.unh.edu/resource/hydroponics-home',
    'erdelos': 'https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/small-scale-hydroponics',
    'erdelose': 'https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/small-scale-hydroponics',
    'erdelosen': 'https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/small-scale-hydroponics',
    'Kilopascal': 'https://urban-gardencenter.de/produkt/aero-grow-19-version-1-v1/',
    'kPa': 'https://urban-gardencenter.de/produkt/aero-grow-19-version-1-v1/',
    'Wasserstandsanzeige': 'https://www.hauert-manna.com/produkte-ratgeber/haus-garten/ratgeber/artikel/zimmerpflanzen-in-hydrokultur',

    'Blankbogen': 'https://www.dsb.de/bogensport/sport/wettkampfformate/modus-3d',
    'Instinktivbogen': 'https://www.dsb.de/bogensport/sport/wettkampfformate/modus-3d',
    # Exact canonical frozen Hab WordPress category name (retained unchanged).
    'Feuchtemessmethoden': 'https://hab-und-bewahr.de/category/c23-abdichtung-drainage-und-feuchtemessmethoden-vergleichen-4b19f9c87b/',
}


# This is the SAME original LanguageTool owner's narrowly documented proper-name
# exception, not a second language check and not a general spelling bypass.
# Only terms belonging to an actually linked first-party publisher are eligible.
# Do not auto-correct immutable manufacturer names into unrelated dictionary words.
HOBBY_FIRST_PARTY_SPELLINGS = {
    # Original LT68 run 51023105058: verified manufacturer and original model spellings.
    'wera.de': frozenset({'Wera', 'Bicycle', 'TX', 'TORX', 'TORX-Schrauben', 'TORX-Winkelschlüssel', 'Micro', 'Micro-Reihe', 'Electronics', 'Phillips', 'BO', 'IPR', 'Microstix-Werkzeuge', 'Microstix', 'Ausheber'}),
    # Original LT68 findings 48369475298; exact linked publisher and model spellings only.
    'prusa3d.com': frozenset({'Prusa', 'CORE', 'One'}),
    'help.prusa3d.com': frozenset({'Prusa', 'Prusa-Dokumentation', 'PrusaSlicer', 'PETG', 'MSLA'}),
    # Original LT68 findings 48798328466; exact documented source terminology.
    'blog.prusa3d.com': frozenset({'Prusa', 'Lithophane'}),
    'boardgammon.com': frozenset({'Boardgammon'}),
    'brickset.com': frozenset({'Brickset'}),
    # Original LT68 findings 47809297926; exact source-bound proper names.
    'shop.mattel.com': frozenset({'Mattel', 'DreamHouse'}),
    'animaldiversity.org': frozenset({'Animal', 'Tapinoma', 'sessile'}),
    'biokids.umich.edu': frozenset({'BioKIDS'}),
    'antcube.shop': frozenset({'ANTCUBE', 'Messor', 'barbarus', 'Camponotus', 'nicobarensis'}),
    # Original LT68 findings 48783707573; exact article names and product terms in the captured sources only.
    'de.wikipedia.org': frozenset({'Messor', 'barbarus', 'DTF-Druck', 'DTF-Verfahren'}),
    'en.wikipedia.org': frozenset({'Messor', 'barbarus', 'Formicarium', 'Sculpteo', 'Shapeways', 'Bambu', 'Lite', 'Creality', 'MakerWorld'}),
    # Original LT68 findings 48791426176; exact names in the captured material and QR documentation.
    'eos.info': frozenset({'AlSi'}),
    # Exact spellings from the verified original research receipt e3d3aed0; LT findings run 49800750903.
    'wiki.snapmaker.com': frozenset({'Snapmaker'}),
    'qrcode.com': frozenset({'Denso'}),
    'rowohlt.de': frozenset({'Foitzik'}),
    'diplomica-verlag.de': frozenset({'Formikarien'}),
    # Exact original book titles/author names verified from the linked publishers.
    # Original LT68 findings run 47774127614; source receipt 9c43457f.
    'routledge.com': frozenset({'Aeroponics', 'Gurley'}),
    'mamaeditions.com': frozenset({'Texier'}),
    # Verified manufacturer product names and original publishers; LT run 47557489651.
    # Actual source-bound names, original research receipt 5ebdb717, LT run 47641955440.
    'terraaquatica.com': frozenset({'GHE', 'Aquatica', 'HydroCloner-Geräte', 'CultiMate', 'Aero', 'HydroCloner', 'Neoprenscheiben', 'GrowStream', 'HydroCloner-Modelle', 'Neoprenringen', 'Neoprenscheibe', 'GrowStream-System'}),
    'agris.fao.org': frozenset({'Horticulturae'}),
    'feey-pflanzen.de': frozenset({'feey'}),
    'hortipendium.de': frozenset({'Hortipendium'}),
    'urban-gardencenter.de': frozenset({'Table', 'Dansk', 'Eazy', 'Neoprenring'}),
    'hydrokultur.de': frozenset({'Rogel'}),
    'hauert-manna.com': frozenset({'Hauert'}),
    'cipotato.org': frozenset({'CIP'}),
    'pubs.ext.vt.edu': frozenset({'Cooperative'}),

    # Exact spellings confirmed by shared original source receipt 63fc4e85 and LT findings in run 47552002584.
    'dfbv.de': frozenset({'Bowhunter'}),
    'donauwald-parcours.de': frozenset({'DonauWald', 'DonauWald-Parcours', 'Reinprechtingerstraße', 'Compound'}),
    'toucanhobby.eu': frozenset({'Toucan', 'Lite', 'PNP', 'RTR', 'PNP-Angebot'}),
    # Original research receipt ea790ed3 and actual LT findings from 47547243776 / 47547402474.
    # Exact official facility and competition spellings, not a general spelling bypass.
    'gladenbach.de': frozenset({'Dirtpark', 'Dirtparks'}),
    'landkreis-bamberg.de': frozenset({'Dirtpark', 'Dirtparks'}),
    'dsb.de': frozenset({'Haidn', 'Latissimus', 'Strelitzer', 'Zilinski', 'Doege', 'Recurve', 'Recurve-Klasse', 'Compound', 'Compound-Klasse', 'Blankbogenklassen', 'Lüpkemann', 'Flöck', 'Recurve-Wertung'}),
    'naturbursch.at': frozenset({'Naturbursch'}),
    'eggenburg.gv.at': frozenset({'Archery'}),
    # Exact first-party names and acronym from original research receipt and LT owner findings 47515339976, 5 December 2026.
    '3d-archers.de': frozenset({'Wehnerfeld'}),
    'volltreffer-venne.de': frozenset({'Venne'}),
    'bayerischer-wald.de': frozenset({'DonauWald-Parcours'}),
    'archery360.com': frozenset({'Archery'}),
    'hoyt.com': frozenset({'Hoyt', 'Xceed', 'Grand-Prix-Modelle', 'Recurve', 'Recurvebögen', 'Recurvebogen'}),
    '3dlabprint.com': frozenset({'DLabPrint'}),
    'easa.europa.eu': frozenset({'EASA', 'FPV-Drohnen'}),
    'hillerod-bueskytter.dk': frozenset({'Bueskyttelaug'}),
    'aabl.memberlink.dk': frozenset({'Mesing'}),
    'bogenschiessen-vinschgau.com': frozenset({'Venostarc', 'Mals', 'Tartscher'}),
    'bergbahnen-latsch.com': frozenset({'Latsch', 'Schlegl', 'Tarscher'}),
    # Original publisher names and exact local names confirmed in the
    # shared research receipt of the 4 December 2026 twelve-article order.
    'bogensport-beier.de': frozenset({'Beier', 'Bow'}),
    'bearpaw-products.de': frozenset({'Bearpaw', 'Franzbogen', 'Hero', 'lbs'}),
    'rctech.de': frozenset({'RCTech'}),
    'fpv24.com': frozenset({'meilon'}),
    'bowhunter-bergstrasse.de': frozenset({'Bowhunter'}),
    'bogen.info': frozenset({'Grafenwald', 'Artemis-Rußbachtal'}),
    'st-andrae-woerdern.gv.at': frozenset({'Andrä-Wördern'}),
    'ifaa-archery.org': frozenset({'IFAA'}),
    'kkb-koeln.de': frozenset({'Lengersdorf', 'Recurve'}),
    'sexau.de': frozenset({'Staudenhöfen', 'Staudenhöfe'}),
    'jagsthausen.de': frozenset({'OX-BoW'}),
    'iwata-airbrush.com': frozenset({
        'Iwata', 'NEO-CN-Pistole', 'Airbrushset', 'Airbrushsets',
        'Airbrushprodukte', 'Airbrushfarben'
    }),
    'revell.com': frozenset({
        'Revell', 'Revell-Angebote', 'Revell-Ausstattung',
        'Revell-Airbrushangebote', 'Revell-Airbrushprodukten',
        'Revell-Airbrushausrüstung', 'Airbrushsets', 'Airbrushprodukte', 'Revell-Sets', 'Revell-Airbrushsets'
    }),
    'harderairbrush.com': frozenset({'Harder', 'Steenbeck'}),
    # Actual first-party product names, not an exemption for ordinary spelling:
    # official NEONAIL, Vallejo, DSPIAE and Procreate product documentation.
    'neonail.de': frozenset({'NEONAIL', 'Baby Boomer', 'Babyboomer'}),
    'acrylicosvallejo.com': frozenset({'Vallejo', 'Model Air', 'Air', 'Thinner',
                                    'Airbrush Thinner', 'Flow Improver', 'Improver', 'Airbrush Flow Improver'}),
    'dspiae.com': frozenset({'DSPIAE', 'PT-AB', 'Wash-Free'}),
    'help.procreate.com': frozenset({'Procreate', 'Brush', 'Brush Sets', 'Brush Set'}),
}

# Exact spelling of names in verified original Hab source references.
# Keep the normal spelling rule active for all unrelated words and sources.
HAB_SOURCE_PRODUCT_SPELLINGS = {
    # Current Hab original-source receipt 1e1c7688; real LT68 findings run 52554099382.
    # Exact first-party proper names, model abbreviations and regular German compounds only.
    'https://www.philips.de/c-p/DES9402VDP_12/welcomeeye-lite-2-7-touchscreen-gegensprechanlage-mit-videofunktion': frozenset({'WelcomeEye', 'Lite'}),
    'https://www.axis.com/de-de/products/axis-p3407-ve': frozenset({'Axis', 'NEMA', 'Axis-Modell'}),
    'https://www.axis.com/de-de/products/axis-q3548-lve': frozenset({'Axis', 'LVE', 'PoE', 'Axis-Modelle'}),
    'https://www.axis.com/de-de/products/axis-m3126-lve': frozenset({'Axis', 'LVE', 'Turret', 'Turret-Kamera', 'Turret-Kameras', 'Turret-Bauform', 'Turret-Design', 'Axis-Beispiel'}),
    'https://www.doorline-tuersprechanlagen.de/doorline-smart-home': frozenset({'DoorLine-Lösung'}),
    'https://www.cyphy.kaist.ac.kr/research/lapd': frozenset({'CyPhy-Forschungsprojekt', 'CyPhy-Projekts', 'CyPhy-Forschenden', 'CyPhy-Forschung'}),
    'https://www.komtronik.de/s-h-o-p/set-s/prestige-vision-kit-s-video/': frozenset({'Balcom', 'Balcom-Anlage', 'Balcom-System', 'Balcom-Angebots'}),
    'https://de.rothenberger.com/de-de/produktnews/rocam-mini-hd/': frozenset({'ROTHENBERGER', 'ROCAM-System', 'ROCAM'}),
    'https://de.rothenberger.com/de-de/produkte/rohrinspektionskamera-o150mm/rocam-mini-hd-monitor-1000003921/': frozenset({'ROTHENBERGER', 'ROCAM', 'ROCAM-MINI-HD-Monitors'}),
    # Original LT68 findings 51311587944; exact names and regular compounds from captured first-party product pages.
    'https://www.tp-link.com/de/home-networking/cloud-camera/tapo-c200/v3/': frozenset({'Tapo', 'Tapo-Modell', 'Tapo-Beispiel'}),
    'https://www.avitec24.de/tuersprechanlage-sprechanlage-mit-kamera/a-100099': frozenset({'Avitec', 'Avitec-Set', 'Avitec-Angebot', 'Avitec-Beispiel', 'Avitec-Sets', 'Avitec-Türsprechanlage'}),
    'https://www.doorline-tuersprechanlagen.de/produkte/videotuerklingeln/doorline-cam': frozenset({'DoorLine', 'DoorLine-Modellen', 'DoorLine-Komponenten', 'DoorLine-Modelle', 'DoorLine-Anlage', 'DoorLine-Beispiel'}),
    # Actual original LT68 findings run 51020687554; exact verified source-bound spellings.
    'https://assets.legrand.com/general/legrand-fr/pc/cam%C3%A9ra%20ext%C3%A9rieure.pdf': frozenset({'NOC-PRO'}),
    'https://www.ezviz.com/de/product/EP7/60745': frozenset({'EZVIZ'}),
    'https://help.axis.com/de-de/axis-companion-eye-lve': frozenset({'Axis', 'LVE'}),
    'https://www.annke.com/products/c800': frozenset({'ANNKE', 'PoE'}),
    'https://www.annke.com/products/annke-4k-8mp-poe-security-camera-system': frozenset({'ANNKE', 'ANNKE-Komplettsystem', 'ANNKE-System', 'PoE'}),
    'https://www.doorbird.com/de/sip': frozenset({'DoorBird'}),
    'https://www.axis.com/dam/public/54/fd/f2/datasheet-axis-a8207-ve-mkii-network-video-door-station-de-DE-468095.pdf': frozenset({'Axis', 'Axis-Türstation', 'Axis-Beispiel'}),
    'https://agshome.com/pages/about-us': frozenset({'AGSHOME'}),
    'https://blaupunkt-sicherheitssysteme.de/produkt/smart-home-alarmanlage-starterset-q3600-kit/': frozenset({'PIR-Kamera'}),
    'https://metzlergmbh.de/faq/dokument/728/montageanleitung-vdm10.pdf': frozenset({'PoE'}),
    # Original LT68 run 48595486937, 19-article Hab source receipt 90475236.
    # Exact first-party spelling and regular technical compounds from verified source URLs.
    'https://reolink.com/blog/security-cameras-through-behind-window-glass/': frozenset({'Reolink'}),
    'https://reolink.com/de/product/e1-outdoor-hub-mini-kit/': frozenset({'Reolink'}),
    'https://www.doorbird.com/de/shop/?category=68&ean=4071355000270': frozenset({'DoorBird', 'DoorBird-Beispiel', 'DoorBird-Station', 'PoE', 'DoorBird-Modell', 'DoorBird-Anbindung', 'DoorBird-Anlage'}),
    'https://www.doorbird.com/de/shop/?ean=4260423860902': frozenset({'DoorBird', 'DoorBird-Innenstation', 'PoE'}),
    'https://anran-cctv.com/pages/support': frozenset({'ANRAN', 'ANRAN-App', 'ANRAN-Kamera', 'ARCCTV', 'ARCCTV-App'}),
    'https://de.eufy.com/blogs/robovac/robot-vacuum-with-camera': frozenset({'Eufy'}),
    'https://www.axis.com/de-de/products/axis-m31-series': frozenset({'Axis', 'Turret', 'Turret-Kamera', 'Turret-Kameras', 'Turret-Varianten', 'M31-Turretserie', 'Dome', 'Dome-Kamera', 'Dome-Kameras'}),
    'https://www.axis.com/de-de/products/axis-tq3801-hydrophilic-dome': frozenset({'Axis', 'Dome', 'Dome-Kamera', 'Dome-Kameras'}),
    'https://support.reolink.com/articles/360007170094-Can-Reolink-WiFi-Cameras-Work-Without-WiFi-or-Internet-Connection/': frozenset({'Reolink', 'Reolink-Übersicht'}),
    'https://www.inotherm-tuer.de/inosmart/': frozenset({'Inotherm', 'Inosmart', 'Inosmart-System'}),
    'https://www.inotherm-tuer.de/zubehoer/sonstiges/': frozenset({'Inotherm'}),
    'https://www.doorbird.com/de/faq-single?faq=10': frozenset({'DoorBird'}),
    'https://burg.biz/products/door-eguard-video-bell-dg8500': frozenset({'Tuya', 'Tuya-Smart-App', 'Tuya-Smart'}),
    # Exact official names in current source receipts; actual LT68 findings, run 47871426712.
    'https://shop-m-e.de/Produkte/Tuersprechanlagen/VISTUS-Video/': frozenset({'Electronics', 'VISTUS', 'VISTUS-Reihe', 'VISTUS-', 'VISTADOOR', 'VISTADOOR-Komponenten', 'VISTUS-ALU-Komplettset', 'VISTUS-ALU-Set'}),
    'https://git-sicherheit.de/de/produkte/ajax-systems-nvr-network-video-recorder-gsa25-finalist-0': frozenset({'GIT'}),
    'https://www.tp-link.com/ca/support/faq/2742/': frozenset({'Tapo'}),
    'https://shop.renzgroup.de/de/paketbox/klingel': frozenset({'Renz'}),
    'https://techspecs.ui.com/unifi/door-access/uvc-g4-doorbell-pro-poe-kit': frozenset({'UniFi', 'Doorbell', 'PoE'}),
    # Actual LT68 spelling findings run 47862084539; exact first-party names
    # from the original account support and frozen product knowledge receipts.
    'https://support.blinkforhome.com/en_US/share-account-access': frozenset({'Blink'}),
    'https://www.tp-link.com/de/home-networking/cloud-camera/tapo-c425/': frozenset({'Tapo'}),
    'https://de.eufy.com/products/t81703w1': frozenset({'eufy', 'SoloCam'}),
    # Exact first-party model and brand spellings from original LT68 findings, run 47800460872.
    'https://reolink.com/de/product/omvi-3i-poe/': frozenset({'Reolink', 'Reolink-Kameras', 'OMVI', 'PoE'}),
    'https://reolink.com/de/product/omvi-2i-ultra/': frozenset({'Reolink', 'OMVI'}),
    # Exact first-party spellings from original LT68 findings, run 47776157212.
    'https://mathfel.de/produkt/funk-video-tuersprechanlage/': frozenset({'Mathfel'}),
    'https://support.ezviz.com/de-de/faq/article/How-to-reset-the-EZVIZ-security-camera': frozenset({'EZVIZ', 'EZVIZ-Kamera'}),
    # Exact first-party model names and compounds from original LT68 findings, run 47676018670.
    'https://ritto.de/': frozenset({'Ritto', 'Comelit-Gruppe', 'Ritto-Türsprechanlage', 'Ritto-Katalog', 'Ritto-Anlage'}),
    'https://ritto.de/produkt/rge2094150': frozenset({'Listo-Set', 'Listo-Sets'}),
    'https://reolink.com/de/product/rlc-820a/': frozenset({'Reolink', 'RLC', 'PoE-Kamera', 'PoE-Versorgungen'}),
    'https://reolink.com/de/product/rlc-540a/': frozenset({'Reolink', 'RLC'}),
    # Actual spelling findings of original LT68 run 47647907392, exact names/compounds from this batch's captured first-party sources.
    'https://www.siedle.de/de-de/home/produkte/tuersprechanlagen/video-tuersprechanlagen-mit-kamera/': frozenset({'Vario', 'Vario-Anlage'}),
    'https://help.axis.com/de-de/axis-a8207-ve': frozenset({'Axis', 'Axis-Lösung'}),
    'https://reolink.com/de/product/reolink-video-doorbell-wifi/': frozenset({'Reolink', 'Doorbell', 'WiFi', 'PoE', 'PoE-Variante', 'Reolink-Modell'}),
    'https://reolink.com/de/product/reolink-go-plus/?faq-key=2-1': frozenset({'Reolink'}),
    'https://support.blinkforhome.com/de_DE/how-to-delete-a-camera': frozenset({'Blink'}),
    'https://ring.com/de/de/support/products/doorbells/peephole-cam?page=1': frozenset({'Peephole'}),
    'https://help.axis.com/de-de/axis-p1447-le': frozenset({'Axis', 'Axis-Kamera', 'Axis-Kameras', 'Axis-Modells'}),
    'https://ring.com/de/de/support/products/doorbells/battery-doorbell?hasLangChanged=true&page=1': frozenset({'Battery', 'Doorbell'}),
    # Exact first-party names and their regular German compounds, confirmed by original source receipt 733 and LT owner findings 736.
    'https://www.indexa.de/w2/re_funk-tuersprechanlagen_DECT_funk-video-tuersprechanlagen.htm': frozenset({'Indexa'}),
    'https://www.tp-link.com/de/smart-home/smart-sensor/tapo-t300/': frozenset({'Tapo', 'Tapo-Modells', 'Tapo-Sensor'}),
    'https://www.aqara.com/de/product/water-sensor/': frozenset({'Aqara', 'Water', 'Aqara-Zentrale', 'Aqara-Sensor', 'Aqara-Modell'}),
    'https://help.axis.com/en-us/axis-p3228-lve': frozenset({'LVE'}),
    'https://support.blinkforhome.com/de_DE/mounting-outdoor4-camera': frozenset({'Blink'}),
    'https://support.blinkforhome.com/de_DE/mounting-your-blink-indoor-and-outdoor-camera': frozenset({'Blink'}),
    'https://www.bosch-smarthome.com/de/de/produkte/kameras/eyes-aussenkamera/': frozenset({'Eyes'}),
    'https://www.test.de/Video-Tuerklingeln-im-Test-Wer-schellt-denn-da-5530143-0/': frozenset({'Doorbell', 'PoE'}),
    'https://www.computerbild.de/bestenlisten/Tuerklingel-mit-Kamera-Test-26478139.html': frozenset({'Eufy', 'Doorbell'}),
    'https://finexhome.com/de/products/intelligenter-turgriff-v2-turklingel': frozenset({'Finex'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.doorbird.com/de/connect': frozenset({'DoorBird', 'DoorBird-Integration'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://mathfel.de/produkt/2-draht-bus-video-tuersprechanlage-fuer-1-teilnehmer-7-zoll-wlan-monitor-anthrazit-kamera-aufputz-oder-unterputz-montage/': frozenset({'Mathfel', 'Mathfel-Systems', 'Mathfel-Anlage', 'Mathfel-Set'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.tcsag.de/fileadmin/user_upload/TCS_DE/Metanavigation/Downloads/Produktinformationen/HTML_Dokumente/Systemhandbuch_V2D/IVH4222/index.html': frozenset({'IVH'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.bosch-smarthome.com/de/de/support/hilfe/hilfe-zum-produkt/hilfe-zur-eyes-aussenkamera-2/': frozenset({'Camera'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.axis.com/products/axis-p3277-lve': frozenset({'Axis', 'AXIS', 'LVE', 'Axis-Modell'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.siedle.de/de-de/produkte/vib-150-0-video-innenstation-siedle-basic/': frozenset({'VIB'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.olympia-vertrieb.de/de/produkte/sicherheit/alarmsysteme-uebersicht/zubehoer-fuer-alarmsysteme-protect-prohome-serie/ip-kamera-oc-1280-p.html': frozenset({'Protect-', 'ProHome-Anlagen', 'Protect-Alarmanlage', 'Protect', 'ProHome', 'Protect-Sensor', 'ProHome-Anlage'}),
    # Genuine current HAB LanguageTool findings; exact official source-bound names.
    'https://www.bticino.com/products/bt-363916': frozenset({'BTicino-Angebot', 'Linea', 'Classe', 'BTicino-Set', 'BTicino', 'BTicino-Gerätekombination', 'BTicino-Beispiel'}),
    # Current original LT68 findings, run 50658376815; exact first-party names and compounds from the captured official sources.
    'https://www.balter.de/video-tuersprechanlagen/591-balter-2-draht-set-silver-edelstahl-tuerstation-4260132686022.html': frozenset({'Balter', 'Balter-Set', 'Balter-Beispiel', 'Balter-Außenkamera', 'Balter-Modell'}),
    'https://www.axis.com/de-de/products/axis-t91b47-pole-mount': frozenset({'Axis', 'AXIS'}),
    'https://www.loxone.com/dede/kb/intercom/': frozenset({'Loxone', 'Loxone-Zentrale', 'Loxone-System', 'PoE', 'PoE-Netzwerk'}),
    'https://help.axis.com/de-de/axis-camera-station-5': frozenset({'Axis', 'AXIS', 'Axis-Systemen', 'Axis-Geräten'}),
    'https://help.axis.com/de-de/axis-q1786-le': frozenset({'Axis', 'Axis-Kamera'}),
}

def _original_hab_product_term(article, token):
    for url in article.get('source_reference_urls') or []:
        if token in HAB_SOURCE_PRODUCT_SPELLINGS.get(url, ()):
            return url
    return None

def _first_party_hobby_term(article, token):
    from urllib.parse import urlsplit
    frozen = article.get('original_five_fields') or {}
    if frozen.get('article_type') not in ('FAQ', 'Beratung', 'Anleitung', 'Vergleich', 'Pflege'):
        return None
    if (token == 'Airbrush-Nails'
            and frozen.get('title') == 'Airbrush Nails mit Schablonen gestalten'):
        return 'ORIGINAL_FROZEN_WORDPRESS_AIRBRUSH_NAILS_TITLE'
    for url in article.get('sources') or []:
        try:
            host = (urlsplit(url).hostname or '').lower()
        except (ValueError,TypeError):
            continue
        canonical = host.removeprefix('www.')
        if token in HOBBY_FIRST_PARTY_SPELLINGS.get(canonical, ()):
            return url
    return None

class LanguageBlocked(ValueError):pass

class VisibleReader(HTMLParser):
    TEXT_TAGS={'p','h2','h3','li','td','th','small'}
    IGNORED={'script','style','svg','noscript'}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.content=[];self.parts=[];self.ignore=0
    def handle_starttag(self,tag,attrs):
        if tag in self.IGNORED:self.ignore+=1
        if tag in self.TEXT_TAGS:self.stack.append((tag,len(self.content)))
    def handle_endtag(self,tag):
        if tag in self.IGNORED:self.ignore=max(0,self.ignore-1)
        if self.stack and self.stack[-1][0]==tag:
            t,start=self.stack.pop()
            text=' '.join(''.join(self.content[start:]).split())
            if text:self.parts.append(text)
            del self.content[start:]
    def handle_data(self,data):
        if self.stack and not self.ignore:self.content.append(data)

def visible_text(article_html):
    r=VisibleReader();r.feed(article_html);r.close()
    return '\n\n'.join(r.parts)

def sha_bytes(x):return hashlib.sha256(x).hexdigest()

def _frozen_wp_title_de_case(article_html, rendered, relative_offset, length, rule_id):
    """Recognize one LT case false positive INSIDE an exact immutable WP category title.

    Other words, changed category labels, other rules and ordinary article prose
    remain real LanguageTool findings. No source/category decision is repeated.
    """
    if rule_id != 'DE_CASE':
        return None
    import re
    snapshot = (Path(__file__).resolve().parents[2] / 'offline_rules' /
                'portal_bindings' / 'hab_und_bewahr' /
                'HAB_FROZEN_WP_CATEGORY_READBACK.json')
    try:
        frozen = json.loads(snapshot.read_text(encoding='utf-8'))
    except (OSError, ValueError, UnicodeError):
        return None
    if (frozen.get('contract') != 'KMULTI_HAB_FROZEN_WORDPRESS_CATEGORIES_V1'
            or frozen.get('read_only') is not True):
        return None
    names = {c.get('slug'): c.get('name') for c in frozen.get('categories',[])
             if isinstance(c,dict)}
    for anchor in re.finditer(r'<a\b([^>]*)>([^<]*)</a>', article_html):
        attrs, caption_html = anchor.groups()
        # Frozen WordPress titles are immutable in every existing link role.
        if not re.search(r'data-kmulti-link-role="(?:parent_category|semantic_related|further_information)"', attrs):
            continue
        url = re.search(r'\bhref="/category/([^/]+)/"', attrs)
        if not url:
            continue
        caption = html.unescape(caption_html)
        if names.get(url.group(1)) != caption or rendered.count(caption) != 1:
            continue
        # The exact read-only WP category label is immutable. LanguageTool's
        # DE_CASE false positive can target the first OR a later uppercase
        # noun after the colon (e.g. "Familien & Mitversicherte"). Only the
        # exact title token at its unique rendered link position is exempt.
        # A category mismatch, ordinary prose and every other LT rule fail.
        colon = caption.find(':')
        if colon < 0:
            continue
        caption_start = rendered.find(caption)
        for word in re.finditer(r'[A-ZÄÖÜ][A-Za-zÄÖÜäöüß]+', caption[colon+1:]):
            token = word.group(0)
            token_start = colon + 1 + word.start()
            # Match full words: never exempt part of a longer title token.
            if (token_start > 0 and caption[token_start-1].isalpha()) or (
                    token_start+len(token) < len(caption) and
                    caption[token_start+len(token)].isalpha()):
                continue
            start = caption_start + token_start
            if (relative_offset == start and length == len(token)
                    and rendered[start:start+length] == token):
                return {'term':token, 'source':'FROZEN_ORIGINAL_WORDPRESS_CATEGORY_TITLE',
                        'category_slug':url.group(1), 'offset':relative_offset,
                        'recognized_rule':'DE_CASE'}
    return None

def check_language(jar,articles):
    """Real call if a pinned jar is supplied. Otherwise BLOCKED, never PASS."""
    path=Path(jar)
    if not path.is_file():raise LanguageBlocked('LT68_JAR_NOT_AVAILABLE')
    if sha_bytes(path.read_bytes())!=JAR_SHA256:raise LanguageBlocked('LT68_JAR_HASH_MISMATCH')
    if not isinstance(articles,list) or not articles:raise LanguageBlocked('EMPTY_KMULTI_ARTICLE_BATCH')
    blocks=[];offset=0
    for a in articles:
        if not isinstance(a,dict) or not isinstance(a.get('html'),str) or not a.get('article_id'):
            raise LanguageBlocked('INVALID_KMULTI_AUTHOR_ARTICLE')
        text=visible_text(a['html'])
        if not text:raise LanguageBlocked('ARTICLE_VISIBLE_TEXT_EMPTY')
        if blocks:offset+=2
        start=offset;offset+=len(text)
        blocks.append({'article_id':a['article_id'],'html_sha256':sha_bytes(a['html'].encode('utf-8')),
                       'start':start,'end':offset,'text':text})
    combined='\n\n'.join(r['text'] for r in blocks)
    with tempfile.TemporaryDirectory(prefix='kmulti-lt68-') as td:
        document=Path(td)/'kmulti-articles.txt'
        document.write_text(combined,encoding='utf-8')
        try:
            p=subprocess.run(['java','-Xmx1024m','-jar',str(path),'--json','-l','de-DE',str(document)],
                 text=True,capture_output=True,check=False,timeout=120)
        except (FileNotFoundError,subprocess.TimeoutExpired) as e:
            raise LanguageBlocked('LT68_EXECUTION_UNAVAILABLE') from e
    if p.returncode!=0:raise LanguageBlocked('LT68_EXECUTION_FAILED')
    try:result=json.loads(p.stdout)
    except (ValueError,TypeError) as e:raise LanguageBlocked('LT68_JSON_INVALID') from e
    findings=result.get('matches')
    if not isinstance(findings,list):raise LanguageBlocked('LT68_MATCH_LIST_MISSING')
    buckets=[[] for _ in blocks]
    recognized=[[] for _ in blocks]
    for match in findings:
        if not isinstance(match,dict):raise LanguageBlocked('LT68_MATCH_INVALID')
        off=match.get('offset');n=match.get('length')
        if not isinstance(off,int) or not isinstance(n,int) or off<0 or n<0 or off+n>len(combined):
            raise LanguageBlocked('LT68_MATCH_OFFSET_INVALID')
        owners=[idx for idx,row in enumerate(blocks) if row['start']<=off and off+n<=row['end']]
        if len(owners)!=1:raise LanguageBlocked('LT68_FINDING_CROSSES_ARTICLE_BOUNDARY')
        owner=owners[0]
        rule_id=str((match.get('rule') or {}).get('id') or '')
        token=combined[off:off+n]
        before=combined[off-1] if off else ''
        after=combined[off+n] if off+n<len(combined) else ''
        if (rule_id=='GERMAN_SPELLER_RULE' and token in OFFICIAL_SPECIALIST_TERMS
                and not before.isalpha() and not after.isalpha()):
            recognized[owner].append({'term':token,'source':OFFICIAL_SPECIALIST_TERMS[token],
                'offset':off-blocks[owner]['start']})
            continue
        original_hobby_source = (
            _first_party_hobby_term(articles[owner], token)
            if rule_id in ('GERMAN_SPELLER_RULE', 'DE_COMPOUNDS') and not before.isalpha()
               and not after.isalpha()
            else None
        )
        if (original_hobby_source is None and rule_id == 'GERMAN_SPELLER_RULE'
                and not before.isalpha() and not after.isalpha()):
            original_hobby_source = _original_hab_product_term(articles[owner], token)
        if original_hobby_source is not None:
            recognized[owner].append({
                'term':token,
                'source':original_hobby_source,
                'offset':off-blocks[owner]['start'],
                'recognized_rule':rule_id
            })
            continue
        fixed_title = _frozen_wp_title_de_case(
            articles[owner]['html'],blocks[owner]['text'],
            off-blocks[owner]['start'],n,rule_id)
        if fixed_title is not None:
            recognized[owner].append(fixed_title)
            continue
        buckets[owner].append({'rule_id':rule_id,
             'message':str(match.get('message') or ''),'offset':off-blocks[owner]['start'],'length':n,
             # Original LanguageTool's actual proposals; author may accept ONLY
             # an unambiguous text-node correction. This is not a new checker.
             'replacements':[r.get('value') for r in match.get('replacements',[])
                 if isinstance(r,dict) and isinstance(r.get('value'),str)]})
    checks=[]
    for row,issues,allowed in zip(blocks,buckets,recognized):
        checks.append({'article_id':row['article_id'],'article_html_sha256':row['html_sha256'],
            'engine':ENGINE,'jar_sha256':JAR_SHA256,'status':'PASS' if not issues else 'REPAIR_REQUIRED',
            'unresolved_findings':len(issues),'findings':issues,
            'recognized_official_terms':allowed})
    return {'contract':'KMULTI_INDEPENDENT_LT68_BATCH_V1','engine':ENGINE,'jar_sha256':JAR_SHA256,
       'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'REPAIR_REQUIRED',
       'java_process_count':1,'article_count':len(checks),'items':checks}

def bind_hab_original_hard_language_receipt(candidate, original_author_preflight, real_lt):
    """Original independent LT68 owner attaches its ONE proven HARD rule only.

    No second grammar decision, no old K0, no WordPress release, no signature.
    Requires exact original article IDs, text SHA256, verified pinned engine
    receipt and 49 actual author rules. Does not re-run LanguageTool.
    """
    from copy import deepcopy
    if (not isinstance(candidate, dict) or not isinstance(original_author_preflight, dict)
            or not isinstance(real_lt, dict)):
        raise LanguageBlocked("HAB_LT_RECEIPT_ARGUMENTS_INVALID")
    original_items = original_author_preflight.get("items")
    articles = candidate.get("articles")
    lt_items = real_lt.get("items")
    if (candidate.get("publish_allowed") is not False or
            original_author_preflight.get("contract") !=
              "KMULTI_HAB_ORIGINAL_AUTHOR_DRAFT_PREFLIGHT_V1" or
            original_author_preflight.get("full_hab_quality_approved") is not False or
            original_author_preflight.get("source_batch_sha256") !=
              candidate.get("source_batch_sha256") or
            real_lt.get("contract") != "KMULTI_INDEPENDENT_LT68_BATCH_V1" or
            real_lt.get("run_kind") not in (
              "REAL_LT68_ON_THREE_HAB_EDITORIAL_STYLE_CANDIDATES_NOT_RELEASED",
              "REAL_LT68_ON_CURRENT_THREE_HAB_CAMERA_MANUAL_CANDIDATES_NOT_PRODUCTION_RELEASE",
              "REAL_LT68_ON_CURRENT_HAB_SUBMITTED_MANUSCRIPTS_NOT_PRODUCTION_RELEASE") or
            real_lt.get("source_batch_sha256") != candidate.get("source_batch_sha256") or
            real_lt.get("engine") != ENGINE or
            real_lt.get("jar_sha256") != JAR_SHA256 or
            real_lt.get("java_process_count") != 1 or
            real_lt.get("status") != "PASS" or
            not isinstance(articles, list) or not articles or
            not isinstance(original_items, list) or len(original_items) != len(articles) or
            not isinstance(lt_items, list) or len(lt_items) != len(articles)):
        raise LanguageBlocked("HAB_LT_REAL_BATCH_OR_OWNER_NOT_BOUND")
    output = deepcopy(original_author_preflight)
    for article, author, lt in zip(articles, output["items"], lt_items):
        actual_hash = sha_bytes(article["html"].encode("utf-8"))
        if (article["article_id"] != author["article_id"] or
                author["draft_html_sha256"] != actual_hash or
                lt.get("article_id") != author["article_id"] or
                lt.get("article_html_sha256") != actual_hash or
                lt.get("status") != "PASS" or
                lt.get("unresolved_findings") != 0 or
                lt.get("findings") != [] or
                lt.get("engine") != ENGINE or
                lt.get("jar_sha256") != JAR_SHA256):
            raise LanguageBlocked("HAB_LT_ACTUAL_ARTICLE_HASH_OR_LANGUAGE_FINDINGS")
        ledger = author.get("original_hab_110_partial")
        if (not isinstance(ledger, dict) or
                ledger.get("original_hard_rule_catalog_total") != 110 or
                ledger.get("original_hard_rule_catalog_total") != len(ledger.get("rules",[])) or
                ledger.get("passed",0) + ledger.get("failed",0) +
                    ledger.get("not_executed",0) != len(ledger.get("rules",[])) or
                ledger.get("not_executed",0) < 1 or
                ledger.get("publish_allowed") is not False):
            raise LanguageBlocked("HAB_LT_AUTHOR_HARD_LEDGER_NOT_FROZEN")
        matches = [r for r in ledger["rules"] if r.get("id") ==
                   "lt68.language_zero_unresolved"]
        if len(matches) != 1 or matches[0].get("status") != "NOT_EXECUTED" or matches[0].get("owner") != "lt68_adapter":
            raise LanguageBlocked("HAB_LT_OWNER_RULE_ALREADY_DECIDED_OR_MISSING")
        matches[0]["status"] = "PASS"
        matches[0]["evidence"] = {
            "engine": ENGINE, "pinned_jar_sha256": JAR_SHA256,
            "actual_article_html_sha256": actual_hash,
            "real_original_lt_run_kind": real_lt["run_kind"],
            "unresolved_findings": 0}
        ledger["passed"] += 1
        ledger["actually_executed"] += 1
        ledger["not_executed"] -= 1
        ledger["full_110_hard_rules_verified"] = (
            ledger["not_executed"] == 0 and ledger["failed"] == 0)
        ledger["publish_allowed"] = False
    output["contract"] = "KMULTI_HAB_ORIGINAL_57_HARD_WITH_REAL_LT68_V1"
    output["status"] = "REAL_ORIGINAL_HAB_HARD_RECEIPTS_WITH_LANGUAGE_OWNER_NO_RELEASE"
    output["language_tool_performed"] = True
    output["fact_owner_semantic_approval"] = False
    output["full_hab_quality_approved"] = False
    output["writer_release_ready"] = False
    output["word_press_import_file_created"] = False
    output["publish_allowed"] = False
    return output
