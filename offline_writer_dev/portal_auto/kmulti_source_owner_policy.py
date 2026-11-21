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

OWN = ('pferde-atelier.de','hobbydepot.de','hobby-depot.de','hab-und-bewahr.de')
HOBBY_PRIMARY = frozenset(('dsb.de','dfbv.de','bssb.de','bsc-heidelberg.de','bsv-erlangen.de','bsc-karlsruhe.de','tsv-jahn-freising.de'))
PUBLIC_AUTHORITIES = frozenset(('bund.de','europa.eu','gov.uk','admin.ch','gouv.fr','gov.au'))
# Official Police Crime Prevention programme of the German federal and state police.
# Authority verified through ProPK's own official imprint / organisation page.
HAB_OFFICIAL_POLICE_PUBLISHERS = frozenset(('polizei-beratung.de',))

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
    else:
        raise SourceBlocked('SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')
    return {'status':'URL_POLICY_APPROVED_NOT_FACT_CHECKED','owner':'SHARED_RESEARCH_OWNER',
            'source_kind':kind,'portal_id':portal_id,'url':url}
