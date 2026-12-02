"""K-Multi shared research owner's ONLY source-admissibility policy.

Security rules matched to latest K0_goal 2026-11-18: official original sites,
Wikipedia *encyclopedia articles*, no own portals, no user blogs/private pages,
HTTPS, no silently trusted redirects. This module never re-decides editorial
portal/category/type and never represents source URL checks as fact verification.
"""
from __future__ import annotations
from urllib.parse import urlsplit, unquote
from ipaddress import ip_address
import re
import json
from pathlib import Path

OWN = ('pferde-atelier.de','hobbydepot.de','hobby-depot.de','hab-und-bewahr.de')
HOBBY_PRIMARY = frozenset(('dsb.de','dfbv.de','bssb.de','bsc-heidelberg.de','bsv-erlangen.de','bsc-karlsruhe.de','tsv-jahn-freising.de'))
PUBLIC_AUTHORITIES = frozenset(('bund.de','europa.eu','gov.uk','admin.ch','gouv.fr','gov.au'))
# Official Police Crime Prevention programme of the German federal and state police.
# Authority verified through ProPK's own official imprint / organisation page.
HAB_OFFICIAL_POLICE_PUBLISHERS = frozenset(('polizei-beratung.de',))

# Portal-neutral original manufacturer / brand-owner documentation.
# Identity must be checked once by the existing research owner before a new
# publisher is registered. Exact hosts only: no arbitrary subdomains, shops
# operated by third parties, blogs or user forums. Official product statements
# concern the issuer's own products; independent claims (law, comparative
# superiority, general safety) need appropriate independent sources.
# Verified issuer identities (2026-12-01):
# Apple support.apple.com; Gira gira.de/information/impressum;
# Axis help.axis.com/en-us and axis.com/contact-us;
# TCS tcsag.de/rechtliches/impressum; Bosch bosch-smarthome.com/de/de/impressum/;
# Finex finexhome.com/de-de/pages/uber-uns; Keytronik keytronik.com/de/produkte;
# Metzler metzler-germany.com/ and edelstahl-tuerklingel.de/metzler-garantieerklaerung.
OFFICIAL_PRODUCT_PUBLISHER_HOSTS = frozenset((
    'apple.com', 'www.apple.com', 'support.apple.com',
    'gira.de', 'www.gira.de', 'katalog.gira.de', 'partner.gira.de',
    'axis.com', 'www.axis.com', 'help.axis.com',
    'tcsag.de', 'www.tcsag.de',
    'bosch-smarthome.com', 'www.bosch-smarthome.com',
    'finexhome.com', 'www.finexhome.com',
    'keytronik.com', 'www.keytronik.com',
    'edelstahl-tuerklingel.de', 'www.edelstahl-tuerklingel.de',
    'metzlergmbh.ch', 'www.metzlergmbh.ch',
    'metzlergmbh.de', 'www.metzlergmbh.de',
    # Original publisher identities checked 2026-12-01 on their owned pages:
    # Gaahleri /about-us; Harder & Steenbeck /pages/impressum;
    # Iwata-Medea official Eclipse product pages; Createx Colors /pages/technical.
    # Only first-party OWN_PRODUCT / OWN_DOCUMENTATION scope. No dealer claims.
    'gaahleri.com', 'www.gaahleri.com', 'support.gaahleri.com',
    'harderairbrush.com', 'www.harderairbrush.com',
    'iwata-airbrush.com', 'www.iwata-airbrush.com',
    'createxcolors.com', 'www.createxcolors.com',
    # Revell official manufacturer shop verified from its own legal notice 2026-12-02; own-product evidence only.
    'revell.com', 'www.revell.com',
    # First-party original product documentation checked 2026-12-02:
    # NEONAIL Baby Boomer own product instructions; Procreate own handbook;
    # Vallejo Model Air own documentation; DSPIAE PT-AB own product page.
    # This admits a publisher for source capture, not its factual claims.
    'neonail.de', 'www.neonail.de',
    'help.procreate.com',
    'acrylicosvallejo.com', 'www.acrylicosvallejo.com',
    'dspiae.com', 'www.dspiae.com',
))



# The same research owner records a justified publisher decision once.
# This is a data registry, not a second editorial or QA authority.
# A previously unknown host is eligible after the owner has checked the
# evidence. Arbitrary research requests cannot grant themselves admission.
SOURCE_REVIEW_REGISTRY = Path(__file__).with_name('KMULTI_REVIEWED_SOURCE_PUBLISHERS.json')
REVIEW_SCOPES = {
    'AUTHORITY': frozenset(('LAW','OFFICIAL_RECOMMENDATION','GENERAL_SAFETY')),
    'SCIENCE': frozenset(('OWN_RESEARCH','SCIENTIFIC_RESULT')),
    'MANUFACTURER': frozenset(('OWN_PRODUCT','OWN_DOCUMENTATION','OWN_PRODUCT_SPECIFICATION')),
    'ASSOCIATION': frozenset(('OWN_FIELD','OWN_EVENT','OWN_FACILITY','OWN_FIRST_HAND_RULES')),
    'TEST_PUBLISHER': frozenset(('OWN_TEST','COMPARATIVE_SUPERIORITY')),
    'SPECIALIST_MEDIA': frozenset(('OWN_FIELD','DOCUMENTED_EXPERT_INFORMATION','OWN_TEST')),
}
def _reviewed_publisher(host, path, portal_id, scope):
    if portal_id not in ('hab_und_bewahr','hobby_depot'):
        return None
    if not SOURCE_REVIEW_REGISTRY.is_file():
        return None
    try:
        data=json.loads(SOURCE_REVIEW_REGISTRY.read_text(encoding='utf-8'))
    except (OSError,ValueError) as exc:
        raise SourceBlocked('SOURCE_REVIEW_REGISTRY_INVALID') from exc
    if data.get('contract')!='KMULTI_SHARED_SOURCE_OWNER_REVIEW_V1' or not isinstance(data.get('decisions'),list):
        raise SourceBlocked('SOURCE_REVIEW_REGISTRY_INVALID')
    for row in data['decisions']:
        if not isinstance(row,dict) or host not in row.get('hosts',[]):
            continue
        category=row.get('source_type')
        if row.get('decision')!='ADMITTED' or category not in REVIEW_SCOPES:
            continue
        # All three KISS criteria require a documented observation and an
        # actual evidence URL, not a score, domain-name inference or checkbox.
        criteria=row.get('criteria',{})
        if not all(isinstance(criteria.get(key),dict) and
                   isinstance(criteria[key].get('finding'),str) and
                   len(criteria[key]['finding'].strip())>=20 and
                   isinstance(criteria[key].get('evidence_url'),str) and
                   urlsplit(criteria[key]['evidence_url']).scheme=='https' and
                   urlsplit(criteria[key]['evidence_url']).hostname in row['hosts']
                   for key in ('origin','competence','traceability')):
            raise SourceBlocked('SOURCE_OWNER_REVIEW_EVIDENCE_INCOMPLETE')
        scopes=row.get('scopes')
        if not isinstance(scopes,list) or not scopes or not set(scopes)<=REVIEW_SCOPES[category]:
            raise SourceBlocked('SOURCE_OWNER_REVIEW_SCOPE_INVALID')
        if scope is not None and scope not in scopes:
            raise SourceBlocked('SOURCE_OWNER_REVIEW_SCOPE_MISMATCH')
        if category=='TEST_PUBLISHER' or 'OWN_TEST' in scopes:
            # Publisher identity is reusable. Every new test document still
            # needs its own real method/result/conflict disclosure reviewed.
            tests=row.get('reviewed_tests',{})
            test=tests.get(path) if isinstance(tests,dict) else None
            if not isinstance(test,dict):
                continue
            if not all(isinstance(test.get(k),str) and len(test[k].strip())>=20
                       for k in ('own_test','method_and_results','interests')):
                raise SourceBlocked('SOURCE_TEST_EVIDENCE_INCOMPLETE')
        return 'VERIFIED_REVIEWED_'+category
    return None

class SourceBlocked(ValueError):
    pass


def host_is(host: str, domain: str) -> bool:
    return host == domain or host.endswith('.'+domain)


def approved_source_url(url: str, portal_id: str, *, factual_claim_scope: str | None = None) -> dict:
    """Owner makes source suitability decision ONCE; factual statements need separate evidence.

    No suffix-matching of unknown .org/.de sites. Official club sites can only
    evidence their own first-hand activities, not global statistics or law.
    """
    if not isinstance(url,str) or not url.strip() or url != url.strip():
        raise SourceBlocked('SOURCE_URL_INVALID')
    if portal_id not in ('hobby_depot','pferdeatelier','hab_und_bewahr'):
        raise SourceBlocked('UNREGISTERED_SOURCE_PORTAL')
    try:
        p=urlsplit(url); host=(p.hostname or '').lower().rstrip('.');port=p.port
    except (ValueError,TypeError) as exc:
        raise SourceBlocked('SOURCE_URL_INVALID') from exc
    if p.scheme!='https' or not host or p.username or p.password or port not in (None,443) or p.fragment:
        raise SourceBlocked('SOURCE_HTTPS_OR_IDENTITY_INVALID')
    if host=='localhost' or host.endswith(('.localhost','.internal','.local')):
        raise SourceBlocked('SOURCE_LOCAL_HOST_FORBIDDEN')
    if re.search(r'[^a-z0-9.-]',host):
        raise SourceBlocked('SOURCE_HOST_FORMAT_INVALID')
    try:
        ip_address(host)
    except ValueError:
        pass
    else:
        raise SourceBlocked('SOURCE_IP_LITERAL_FORBIDDEN')
    if any(host_is(host,own) for own in OWN):
        raise SourceBlocked('SOURCE_OWN_PORTAL_FORBIDDEN')
    if host_is(host,'wikipedia.org'):
        path=unquote(p.path)
        if not path.startswith('/wiki/'):
            raise SourceBlocked('WIKIPEDIA_ARTICLE_REQUIRED')
        title=path[len('/wiki/'):].lower()
        if not title or ':' in title or title.startswith('special'):
            raise SourceBlocked('WIKIPEDIA_ARTICLE_REQUIRED')
        return {'status':'URL_POLICY_APPROVED_NOT_FACT_CHECKED','owner':'SHARED_RESEARCH_OWNER',
                'source_kind':'WIKIPEDIA_ENCYCLOPEDIA_ARTICLE','portal_id':portal_id,'url':url}
    if any(host_is(host,domain) for domain in PUBLIC_AUTHORITIES):
        kind='OFFICIAL_AUTHORITY'
    elif portal_id=='hab_und_bewahr' and any(host_is(host,domain) for domain in HAB_OFFICIAL_POLICE_PUBLISHERS):
        kind='VERIFIED_OFFICIAL_GERMAN_POLICE_PUBLISHER'
    elif portal_id=='hab_und_bewahr' and host in ('lda.bayern.de','www.lda.bayern.de'):
        kind='VERIFIED_OFFICIAL_BAVARIAN_DATA_PROTECTION_AUTHORITY'
    elif portal_id=='hobby_depot' and any(host_is(host,domain) for domain in HOBBY_PRIMARY):
        if not any(host_is(host,d) for d in ('dsb.de','dfbv.de','bssb.de')) and factual_claim_scope not in ('OWN_EVENT','OWN_FACILITY','OWN_FIRST_HAND_RULES'):
            raise SourceBlocked('CLUB_SITE_ONLY_FOR_OWN_FIRST_HAND_FACTS')
        kind='VERIFIED_PRIMARY_ASSOCIATION_OR_CLUB_DOMAIN'
    elif host in OFFICIAL_PRODUCT_PUBLISHER_HOSTS:
        # Admit the publisher, not the truth of a claim. The existing source
        # capture and semantic fact owner still have to verify the evidence.
        if factual_claim_scope not in (None, 'OWN_PRODUCT', 'OWN_DOCUMENTATION', 'OWN_PRODUCT_SPECIFICATION'):
            raise SourceBlocked('MANUFACTURER_SOURCE_ONLY_FOR_OWN_PRODUCT_FACTS')
        kind='VERIFIED_OFFICIAL_PRODUCT_PUBLISHER'
    else:
        kind=_reviewed_publisher(host,p.path,portal_id,factual_claim_scope)
        if kind is None:
            # Keep fail-closed safety; this is a repair request for the same
            # research owner, not a permanent domain ban or user permission.
            raise SourceBlocked('SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS:SOURCE_OWNER_REVIEW_REQUIRED')
    return {'status':'URL_POLICY_APPROVED_NOT_FACT_CHECKED','owner':'SHARED_RESEARCH_OWNER',
            'source_kind':kind,'portal_id':portal_id,'url':url}
