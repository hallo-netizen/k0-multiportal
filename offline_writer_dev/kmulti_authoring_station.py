"""K-Multi: getrennte, offline pruefbare Schreiber-Auftraege fuer Hab & Bewahr.

Ein Eingang; genau eine bestehende Beitragsartentscheidung; genau ein
vollstaendiges Hab-Regelbuch. Kein Referenzsystem-Aufruf, keine Quelle aus dem
Pferdeatelier als Laufzeitregel, kein Web-/WordPress-/KI-Zugang.
Das Modul schreibt bewusst keinen Artikel ohne belegte Recherche und
einen nachweislich angebundenen, vollstaendigen Qualitaetsablauf.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

BINDINGS = Path(__file__).resolve().parents[1] / "offline_rules" / "portal_bindings" / "hab_und_bewahr"
if str(BINDINGS) not in sys.path:
    sys.path.insert(0, str(BINDINGS))

from kmulti_common_research_entry import prepare_shared_research
from kmulti_existing_research_handoff import bind_existing_research


class AuthoringBlocked(ValueError):
    pass


def repair_hobby_author_from_existing_language_owner(draft, language_receipt):
    """Execute a real, conservative text repair at the EXISTING shared author.

    Accept only ONE genuine LT68 suggestion for a unique visible word inside
    an existing paragraph. Never change WordPress fields, facts, links, source
    receipts, quality verdicts, or editorial rules. Unclear edits go back to
    the same author, not to a new worker. The revised draft MUST be checked by
    the original LanguageTool owner again before it can proceed.
    """
    from copy import deepcopy
    import re
    from hobby_trial.kmulti_lt68 import JAR_SHA256, visible_text, _first_party_hobby_term

    articles = draft.get("articles") if isinstance(draft, dict) else None
    proofs = language_receipt.get("items") if isinstance(language_receipt, dict) else None
    if (not isinstance(draft, dict) or draft.get("publish_allowed") is not False
            or not isinstance(draft.get("source_batch_sha256"), str)
            or not isinstance(articles, list) or not articles
            or not isinstance(language_receipt, dict)
            or language_receipt.get("contract") != "KMULTI_INDEPENDENT_LT68_BATCH_V1"
            or language_receipt.get("engine") != "LanguageTool 6.8"
            or language_receipt.get("jar_sha256") != JAR_SHA256
            or language_receipt.get("status") != "REPAIR_REQUIRED"
            or language_receipt.get("java_process_count") != 1
            or language_receipt.get("article_count") != len(articles)
            or not isinstance(proofs, list) or len(proofs) != len(articles)):
        raise AuthoringBlocked("HOBBY_AUTHOR_REPAIR_ORIGINAL_LT_OWNER_REQUIRED")

    result = deepcopy(draft)
    changes = []
    word = re.compile(r"[A-Za-zÄÖÜäöüß]+(?:-[A-Za-zÄÖÜäöüß]+)*\Z")
    def spelling_distance(a,b):
        previous=list(range(len(b)+1))
        for i,ca in enumerate(a,1):
            current=[i]
            for j,cb in enumerate(b,1):
                current.append(min(previous[j]+1,current[-1]+1,
                                   previous[j-1]+(ca!=cb)))
            previous=current
        return previous[-1]
    for article, proof, target in zip(articles, proofs, result["articles"]):
        html = article.get("html")
        if (not isinstance(html, str) or not isinstance(article.get("article_id"), str)
                or not isinstance(article.get("original_five_fields"), dict)
                or proof.get("article_id") != article["article_id"]
                or proof.get("article_html_sha256") !=
                    hashlib.sha256(html.encode("utf-8")).hexdigest()
                or proof.get("status") not in ("PASS", "REPAIR_REQUIRED")
                or not isinstance(proof.get("findings"), list)
                or proof.get("unresolved_findings") != len(proof["findings"])):
            raise AuthoringBlocked("HOBBY_AUTHOR_REPAIR_STALE_OR_FOREIGN_TEXT")
        visible = visible_text(html)
        edits = []
        for finding in proof["findings"]:
            if not isinstance(finding, dict):
                raise AuthoringBlocked("HOBBY_AUTHOR_REPAIR_INVALID_LANGUAGE_FINDING")
            offset, length = finding.get("offset"), finding.get("length")
            proposals = finding.get("replacements")
            # Multiple proposed rewrites are an editorial decision: do not guess.
            if (not isinstance(offset, int) or not isinstance(length, int)
                    or offset < 0 or length < 1 or offset + length > len(visible)
                    or not isinstance(proposals, list) or not 1 <= len(proposals) <= 12
                    or any(not isinstance(x,str) or len(x)>70 or
                           not word.fullmatch(x) for x in proposals)):
                continue
            original = visible[offset:offset + length]
            if not word.fullmatch(original):
                continue
            # Never turn an independently documented manufacturer or a frozen
            # WordPress search term into the nearest German dictionary word.
            # This is the original author's edit guard, not a QA exemption.
            if _first_party_hobby_term(article, original) is not None:
                continue
            if len(proposals)==1:
                replacement=proposals[0]
            else:
                # Genuine LT68 suggestions are ranked, but never choose a
                # merely first-ranked guess. Exactly ONE edit-distance winner
                # with at most two character edits is permitted.
                if finding.get("rule_id")!="GERMAN_SPELLER_RULE":
                    continue
                ordered=sorted((spelling_distance(original,x),x)
                               for x in set(proposals))
                if (len(ordered)<2 or ordered[0][0]>2 or
                        ordered[0][0]==ordered[1][0]):
                    continue
                replacement=ordered[0][1]
            if (original == replacement or html.count(original) != 1):
                continue
            pos = html.find(original)
            # Never rewrite attributes, URLs, headings, evidence markers or
            # frozen WP metadata. Only a literal text-node word in <p>.
            if (html.rfind("<", 0, pos) > html.rfind(">", 0, pos)
                    or html.rfind("<p", 0, pos) <= html.rfind("</p", 0, pos)
                    or (html.find("<", pos) != -1
                        and pos + len(original) > html.find("<", pos))):
                continue
            edits.append((pos, original, replacement, finding.get("rule_id")))
        previous = len(html) + 1
        for pos, old, new, rule_id in sorted(edits, reverse=True):
            if pos + len(old) > previous:
                continue
            html = html[:pos] + new + html[pos + len(old):]
            previous = pos
            changes.append({"article_id": article["article_id"],
                            "rule_id": rule_id, "old_word": old, "new_word": new})
        target["html"] = html
    if not changes:
        raise AuthoringBlocked("HOBBY_ORIGINAL_AUTHOR_NO_UNAMBIGUOUS_CORRECTION")
    if any({k: v for k, v in original.items() if k != "html"} !=
           {k: v for k, v in revised.items() if k != "html"}
           for original, revised in zip(articles, result["articles"])):
        raise AuthoringBlocked("HOBBY_AUTHOR_CHANGED_ORIGINAL_IDENTITY")
    return {
        "contract": "KMULTI_EXISTING_AUTHOR_REPAIR_EXECUTED_V1",
        "status": "EXISTING_AUTHOR_REVISED_REAL_HTML_LANGUAGE_RECHECK_REQUIRED",
        "owner": "KMULTI_HOBBY_AUTHOR",
        "source_batch_sha256": draft["source_batch_sha256"],
        "repaired_draft": result,
        "actual_text_edits": changes,
        "original_language_owner_must_recheck": True,
        "original_source_owner_receipt_must_rebind_after_html_change": True,
        "quality_approved": False,
        "publish_allowed": False,
    }




def repair_hobby_author_from_original_quality_owner(draft, handoff):
    """Same shared author repairs proven, unambiguous QA formatting findings.

    The ORIGINAL one quality owner has already decided failures. Do not run
    a second checker, select another owner, or approve any rule here.
    """
    from copy import deepcopy
    import re
    if (not isinstance(draft, dict) or draft.get("publish_allowed") is not False
            or not isinstance(draft.get("articles"), list) or not draft["articles"]
            or not isinstance(handoff, dict)
            or handoff.get("contract") != "KMULTI_HOBBY_EXISTING_REPAIR_HANDOFF_V1"
            or handoff.get("source_batch_sha256") != draft.get("source_batch_sha256")
            or handoff.get("next_original_owner") != "KMULTI_HOBBY_AUTHOR"
            or handoff.get("same_original_author_batch") is not True
            or not isinstance(handoff.get("groups"), list)):
        raise AuthoringBlocked("HOBBY_AUTHOR_REPAIR_ORIGINAL_QA_HANDOFF_REQUIRED")
    path = (Path(__file__).resolve().parents[1] /
            "offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json")
    values = json.loads(path.read_text(encoding="utf-8"))
    classes = values["global"]["canonical_table_classes"]
    if not isinstance(classes, list) or not classes or not all(
            isinstance(c, str) and re.fullmatch(r"[a-z0-9-]+", c)
            for c in classes):
        raise AuthoringBlocked("HOBBY_AUTHOR_ORIGINAL_TABLE_CLASSES_MISSING")
    original_rows = draft["articles"]
    revised = deepcopy(draft)
    by_id = {a.get("article_id"): a for a in revised["articles"]
             if isinstance(a, dict)}
    if len(by_id) != len(original_rows):
        raise AuthoringBlocked("HOBBY_AUTHOR_ORIGINAL_ARTICLE_IDS_INVALID")
    edits = []
    for group in handoff["groups"]:
        if (not isinstance(group, dict)
                or not isinstance(group.get("findings"), list)):
            raise AuthoringBlocked("HOBBY_AUTHOR_ORIGINAL_QA_FINDINGS_INVALID")
        if group.get("original_rule_owner") != "table_checker":
            continue
        for finding in group["findings"]:
            if not isinstance(finding, dict):
                raise AuthoringBlocked("HOBBY_AUTHOR_ORIGINAL_QA_FINDINGS_INVALID")
            if finding.get("rule_id") != "table.canonical_classes":
                continue
            article_id = finding.get("article_id")
            if article_id not in by_id:
                raise AuthoringBlocked("HOBBY_AUTHOR_ORIGINAL_QA_ARTICLE_MISMATCH")
            article = by_id[article_id]
            html = article.get("html")
            if not isinstance(html, str):
                raise AuthoringBlocked("HOBBY_AUTHOR_ORIGINAL_HTML_MISSING")
            def apply_original_table_class(match):
                tag = match.group()
                cls = re.search(r'\bclass="([^"]*)"', tag, re.I)
                if cls:
                    if any(c in cls.group(1).split() for c in classes):
                        return tag
                    return (tag[:cls.start(1)] +
                            " ".join((cls.group(1), classes[0])).strip() +
                            tag[cls.end(1):])
                return tag[:-1] + ' class="' + classes[0] + '">'
            fixed = re.sub(r"<table\b[^>]*>", apply_original_table_class,
                           html, flags=re.I)
            if fixed != html:
                article["html"] = fixed
                edits.append({"article_id": article_id,
                              "rule_id": "table.canonical_classes",
                              "original_owner": "table_checker",
                              "actual_html_changed": True})
    if not edits:
        raise AuthoringBlocked("HOBBY_AUTHOR_NO_SAFE_ORIGINAL_QA_TEXT_REPAIR")
    if any({k:v for k,v in old.items() if k != "html"} !=
           {k:v for k,v in new.items() if k != "html"}
           for old, new in zip(original_rows, revised["articles"])):
        raise AuthoringBlocked("HOBBY_AUTHOR_CHANGED_FROZEN_WORDPRESS_FIELDS")
    return {"contract":"KMULTI_EXISTING_AUTHOR_REPAIR_EXECUTED_V1",
            "status":"EXISTING_AUTHOR_REPAIRED_ORIGINAL_QA_FORMATTING",
            "owner":"KMULTI_HOBBY_AUTHOR",
            "source_batch_sha256":draft["source_batch_sha256"],
            "repaired_draft":revised,"actual_text_edits":edits,
            "original_language_owner_must_recheck":True,
            "original_source_owner_receipt_must_rebind_after_html_change":True,
            "quality_approved":False,"publish_allowed":False}


def inspect_hab_editorial_style(article_html, *, require_merksatz=False):
    """Hab editorial structure within existing K-Multi author-owner, not fact QA."""
    import html as html_library
    import re

    if not isinstance(article_html, str) or not article_html.strip():
        raise AuthoringBlocked("HAB_EDITORIAL_BODY_MISSING")
    roles = re.findall(r'data-kmulti-editorial="([^"]+)"', article_html)
    if set(roles) - {"merksatz", "achtung"}:
        raise AuthoringBlocked("HAB_EDITORIAL_UNKNOWN_ROLE")

    def find_boxes(role):
        pattern = (r'<aside\b(?=[^>]*data-kmulti-editorial="' +
                   role + r'")[^>]*>.*?</aside>')
        matches = list(re.finditer(pattern, article_html, flags=re.S))
        if len(matches) != roles.count(role):
            raise AuthoringBlocked("HAB_EDITORIAL_MARKUP_UNBOUND:" + role)
        return matches

    merkboxes = find_boxes("merksatz")
    warnboxes = find_boxes("achtung")
    if len(merkboxes) > 1:
        raise AuthoringBlocked("HAB_EDITORIAL_DUPLICATE_MERKSATZ")
    if len(warnboxes) > 1:
        raise AuthoringBlocked("HAB_EDITORIAL_DUPLICATE_WARNING")
    if require_merksatz and not merkboxes:
        raise AuthoringBlocked("HAB_EDITORIAL_MERKSATZ_REQUIRED")
    conclusion = re.search(r'<section\b(?=[^>]*data-kmulti-block="conclusion")',
                           article_html)

    def validate_box(match, role, heading, min_words, max_words):
        snippet = match.group()
        expected = ("hab-editorial-merksatz" if role == "merksatz"
                    else "hab-editorial-warnung")
        if expected not in snippet.split(">", 1)[0]:
            raise AuthoringBlocked("HAB_EDITORIAL_CLASS_MISSING:" + role)
        content = re.search(r'<strong>\s*(' + heading +
                            r')\s*</strong>\s*<p>(.*?)</p>', snippet, flags=re.S)
        if not content or re.search(r'<(?:a|script|img)\b', snippet):
            raise AuthoringBlocked("HAB_EDITORIAL_CONTENT_INVALID:" + role)
        plain = " ".join(html_library.unescape(
            re.sub(r'<[^>]+>', " ", content.group(2))).split())
        if not min_words <= len(plain.split()) <= max_words:
            raise AuthoringBlocked("HAB_EDITORIAL_LENGTH_INVALID:" + role)
        if (not article_html.startswith("<article") or
                (conclusion and match.start() >= conclusion.start())):
            raise AuthoringBlocked("HAB_EDITORIAL_POSITION_INVALID:" + role)
        rest = article_html[:match.start()] + article_html[match.end():]
        rest_visible = " ".join(html_library.unescape(
            re.sub(r'<[^>]+>', " ", rest)).split()).casefold()
        if plain.casefold() in rest_visible:
            raise AuthoringBlocked("HAB_EDITORIAL_DUPLICATE_TEXT:" + role)
        return {"label": content.group(1), "words": len(plain.split())}

    merk = (validate_box(merkboxes[0], "merksatz", "Merksatz", 7, 45)
            if merkboxes else None)
    warn = (validate_box(warnboxes[0], "achtung", "Wichtig|Achtung", 10, 65)
            if warnboxes else None)
    return {
        "status": ("MERKSATZ_FORMAT_PASS_NOT_FACT_RELEASE" if merk
                   else "MERKSATZ_NOT_PRESENT_OLD_DRAFT"),
        "merksatz_count": len(merkboxes),
        "warning_count": len(warnboxes),
        "merksatz": merk,
        "warning": warn,
        "warning_semantic_risk_and_action_approved": False,
        "publish_allowed": False,
    }



def inspect_hab_original_hard_subset(article, source_row, *, rulebook, required_blocks, required_lists, wp_category_readback):
    """Run precisely named, actually measurable Hab HARD rules in EXISTING author owner.

    Never treat the remaining unexecuted 110-catalog entries as PASS. Source
    meaning, semantic appropriateness and release remain independent blockers.
    This is K-MULTI code; it does not import/call original legacy Referenzsystem.
    """
    import re
    import html as htmllib

    body = article["html"]
    values = rulebook["grundregeln_original_unveraendert"]["allgemeine_regelwerte_vollkopie"]
    catalog = rulebook["grundregeln_original_unveraendert"]["regelkatalog_vollkopie"]["rules"]
    hard = [x for x in catalog if x["classification"] == "HARD"]
    if len(hard) != 110 or len({x["id"] for x in hard}) != 110:
        raise AuthoringBlocked("HAB_ORIGINAL_110_CATALOG_INTEGRITY_FAIL")
    def text_only(x):
        return " ".join(htmllib.unescape(re.sub(r"<[^>]+>", " ", x)).split())
    def word_count(x):
        return len(text_only(x).split())
    def check(condition, reason):
        return {"pass": bool(condition), "evidence": reason}

    h2s = [text_only(x) for x in re.findall(r"<h2\b[^>]*>(.*?)</h2>", body, re.S | re.I)]
    paras = len(re.findall(r"<p\b", body, re.I))
    lists = list(re.finditer(r"<ul\b[^>]*>(.*?)</ul>", body, re.S | re.I))
    max_list = max([(len(re.findall(r"<li\b", x.group(1), re.I))) for x in lists] or [0])
    links = list(re.finditer(r"<a\b([^>]*)>(.*?)</a>", body, re.S | re.I))
    link_roles = re.findall(r'data-kmulti-link-role="([^"]+)"', body)
    # The selected original rulebook alone sets cardinality and required roles.
    # Assess once; all existing receipts reuse these observations.
    required_link_count=values["global"]["visible_links_exact"]
    required_link_roles=values["global"]["required_link_roles"]
    link_count_ok=(len(links)==required_link_count and
        len(re.findall(r'<a\b[^>]*>',body,re.I))==len(links))
    link_roles_ok=sorted(link_roles)==sorted(required_link_roles)
    link_paths_ok=all(
        (m:=re.search(r'\bhref="(/category/[^"]+)"',a.group(0))) is not None
        and '://' not in m.group(1) and '..' not in m.group(1) for a in links)
    observed_blocks = re.findall(r'data-kmulti-block="([^"]+)"', body)
    observed_lists = re.findall(r'<ul\b[^>]*data-kmulti-list="([^"]+)"', body)
    sect_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', body)
    tables = re.findall(r"<table\b([^>]*)>(.*?)</table>", body, re.S | re.I)
    conclusion = re.search(r'<section\b(?=[^>]*data-kmulti-block="conclusion")[^>]*>(.*?)</section>', body, re.S)
    further = re.search(r'<section\b(?=[^>]*data-kmulti-block="further_information")[^>]*>(.*?)</section>', body, re.S)
    post = re.search(r"</table>\s*<p>(.*?)</p>", body, re.S)
    settings = values["ppm_parity"]
    table = tables[0] if len(tables) == 1 else ("", "")
    table_rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", table[1], re.S | re.I)
    headings = [text_only(x) for x in re.findall(r"<th\b[^>]*>(.*?)</th>", table[1], re.S | re.I)]
    cells = [[text_only(x) for x in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S | re.I)]
             for row in table_rows]
    cells = [r for r in cells if r]
    sentence_count = len(re.findall(r"(?<=[.!?])\s+", text_only(post.group(1)))) + 1 if post else 0
    # A factual reference ID being present proves only its binding, not truth.
    claims = source_row.get("fact_rows", [])
    refs = re.findall(r'data-fact-id="([^"]+)"', body)
    hashes = re.findall(r'data-source-hash="([^"]+)"', body)
    expected = {x["fact_id"]:x["retrieved_original_sha256"] for x in claims}
    # The authoritative source is checked once; it may be cited in multiple
    # separate sections. Bind EVERY displayed citation to the same receipt.
    actual = list(zip(refs, hashes)) if len(refs) == len(hashes) else []
    further_html = further.group(1) if further else ""
    # Numeric checks read their exact limits from the same selected Hab book.
    # Normal sections exclude table, conclusion and further-information.
    section_rows = [(m.group(1), m.group(2)) for m in re.finditer(
        r'<section\b(?=[^>]*data-kmulti-block="([^"]+)")[^>]*>(.*?)</section>',
        body, re.S | re.I)]
    normal_rows = [(typ, html) for typ, html in section_rows
                   if typ not in ("table","conclusion","further_information")]
    def policy_words(value):
        return len(re.findall(r'\b[\wÄÖÜäöüß-]+\b',text_only(value),re.U))
    total_policy_words = policy_words(body)
    sec_lengths = [policy_words(re.sub(r'<h2\b[^>]*>.*?</h2>',' ',chunk,flags=re.S|re.I))
                   for _,chunk in normal_rows]
    conclusion_words = policy_words(conclusion.group(1)) if conclusion else 0
    concl_count = len(re.findall(r'<p\b',conclusion.group(1))) if conclusion else 0
    conclusion_share = conclusion_words / total_policy_words if total_policy_words else 0.0
    intro = re.search(r'<p\b[^>]*data-kmulti-block="intro"[^>]*>(.*?)</p>',body,re.S|re.I)
    intro_words = policy_words(intro.group(1)) if intro else 0
    intro_first = bool(re.match(
        r'(?s)^\s*<article\b[^>]*>\s*<p\b[^>]*data-kmulti-block="intro"',body))
    post_h2 = [chunk for typ,chunk in section_rows if typ!="table"]
    adjacent_headings = bool(re.search(r'</h[2-6]>\s*<h[2-6]\b',body,re.I))
    heading_normalized = [re.sub(r'\W+',' ',x.casefold()).strip() for x in h2s]
    valid_type = article['original_five_fields']['article_type']
    # The frozen original Hab type book, not a two-type switch, owns these
    # requirements. "Anleitung" wraps its K0 source package under "rules".
    type_package = rulebook["typspezifische_originalregeln_vollkopie"].get(valid_type)
    if not isinstance(type_package, dict):
        raise AuthoringBlocked("HAB_HARD_SUBSET_UNEXPECTED_ORIGINAL_TYPE")
    original_type_rules = type_package.get("rules", type_package)
    conclusion_minimum = original_type_rules.get("conclusion_min_ratio")
    if not isinstance(conclusion_minimum, (int, float)) or not 0 < conclusion_minimum < 1:
        raise AuthoringBlocked("HAB_HARD_SUBSET_TYPE_RULES_INCOMPLETE")

    from html.parser import HTMLParser
    class Balanced(HTMLParser):
        VOID={"br","hr","img","input","link","meta","source","wbr","area","base","col"}
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack=[]
            self.good=True
        def handle_starttag(self,tag,attrs):
            if tag not in self.VOID:self.stack.append(tag)
        def handle_startendtag(self,tag,attrs):
            return
        def handle_endtag(self,tag):
            if tag in self.VOID:return
            if not self.stack or self.stack[-1]!=tag:self.good=False
            else:self.stack.pop()
    balance_parser=Balanced()
    try:balance_parser.feed(body);balance_parser.close()
    except ValueError:balance_parser.good=False
    html_balanced=balance_parser.good and not balance_parser.stack
    plain_all=text_only(body).casefold()
    section_matches=list(re.finditer(
        r'<section\b(?=[^>]*data-kmulti-block="([^"]+)")[^>]*>(.*?)</section>',body,re.S|re.I))
    def link_section(link):
        found=[z.group(1) for z in section_matches
               if z.start()<=link.start() and link.end()<=z.end()]
        return found[0] if len(found)==1 else None
    link_sections=[link_section(x) for x in links]
    type_section_orders = {
        "Beratung": ['intro','criteria','body-2','table','body-3','body-4',
                     'decision','conclusion','further_information'],
        "Vergleich": ['intro','options','body-2','table','body-3','body-4',
                      'comparison','conclusion','further_information'],
        "Produktvergleich": ['intro','options','body-2','table','body-3','body-4',
                      'comparison','conclusion','further_information'],
        "Anleitung": ['intro','preparation','steps','table','risks','mistakes',
                      'verification','conclusion','further_information'],
        # Original Hab FAQ has its own frozen rules; only this previously
        # omitted existing type's HTML layout must be bound here.
        "FAQ": ['intro','answer','details','table','checklist','body-4',
                'questions','conclusion','further_information'],
    }
    if valid_type not in type_section_orders:
        raise AuthoringBlocked("HAB_HARD_SUBSET_TYPE_LAYOUT_NOT_BOUND")
    wanted_order = type_section_orders[valid_type]
    body_first_sentence=(re.split(r'(?<=[.!?])\s+',text_only(intro.group(1)))[0]
                         if intro else '')
    significant_terms=[t.casefold() for t in re.findall(r'\b[\wÄÖÜäöüß-]+\b',
        article['original_five_fields']['target_keyword'],re.U)
        if len(t)>=4]
    first_words=policy_words(body_first_sentence)
    first_overlap=bool(significant_terms and
        any(t in body_first_sentence.casefold() for t in significant_terms))

    # Direct source-equivalent editorial checks from the ALREADY selected
    # Hab rulebook. Only deterministic surface/heading rules, no semantic
    # truth judgment, no second proof owner.
    from collections import Counter
    def normalize_heading(txt):
        txt=text_only(txt).casefold().replace("ß","ss")
        return " ".join(re.sub(r"[^a-z0-9äöü]+"," ",txt).split())
    normalized_headings=[normalize_heading(x) for x in h2s]
    special={"fazit","weiterführende informationen","weiterfuehrende informationen"}
    substantial=[z for z in normalized_headings if z and z not in special]
    kw_cfg=values['heading']
    kw_stop=set(kw_cfg['significant_keyword_stop_tokens'])
    kw=[t for t in normalize_heading(article['original_five_fields']['target_keyword']).split()
        if len(t)>=4 and t not in kw_stop]
    kw_counts={t:sum(t in h.split() for h in normalized_headings) for t in set(kw)}
    lead_count=Counter(h.split()[0] for h in substantial)
    end_count=Counter(h.split()[-1] for h in substantial)
    plain_cf=text_only(body).casefold()
    forbidden_generated=[p for p in values['surface']['forbidden_generator_phrases']
                         if p.casefold() in plain_cf]
    # Exact original sentence-normalization threshold, without inventing
    # fact meaning or a new language-tool result.
    normal_sentences=[]
    for piece in re.split(r'(?<=[.!?])\s+',text_only(body)):
        if policy_words(piece)>=5:
            normal_sentences.append(normalize_heading(piece))
    repeated=Counter(normal_sentences)
    sentence_duplicate_excess=sum(max(0,n-1) for n in repeated.values())
    sentence_duplicate_ratio=(
        sentence_duplicate_excess/len(normal_sentences) if normal_sentences else 0)
    sig_stops={"der","die","das","den","dem","des","ein","eine","einer","eines",
        "und","oder","mit","ohne","für","fuer","von","vor","nach","bei","im",
        "in","am","an","auf","aus","zu","zum","zur","ist","sind","wird",
        "werden","was","wie","wann","warum","welche","welcher","welches"}
    def signature(t):
        return {v for v in normalize_heading(t).split()
                if len(v)>=4 and v not in sig_stops}
    heads=[(h,signature(h)) for h in substantial if signature(h)]
    similar_pairs=[]
    max_sim=float(settings['headings']['near_duplicate_token_similarity'])
    for j,(h1,set1) in enumerate(heads):
        for h2,set2 in heads[j+1:]:
            similarity=len(set1&set2)/len(set1|set2)
            if similarity>=max_sim:
                similar_pairs.append((h1,h2,similarity))

    actual_hard = {
        "structure.paragraph_floor":check(
            paras >= settings["content"]["minimum_paragraphs"],
            {"actual":paras,"minimum":settings["content"]["minimum_paragraphs"]}),
        "structure.list_minimum_items":check(
            max_list >= settings["lists"]["minimum_items_in_one_list"],
            {"actual":max_list,"minimum":settings["lists"]["minimum_items_in_one_list"]}),
        "conclusion.minimum_paragraphs":check(
            bool(conclusion) and len(re.findall(r"<p\b",conclusion.group(1)))>=2,
            {"actual":len(re.findall(r"<p\b",conclusion.group(1))) if conclusion else 0,"minimum":2}),
        "links.visible_exact":check(link_count_ok,{"actual":len(links),"required":required_link_count}),
        "links.required_roles":check(link_roles_ok,{"roles":sorted(link_roles)}),
        "links.relative_internal_only":check(link_paths_ok,{"count":len(links)}),
        "structure.body_h1_forbidden":check(not re.search(r"<h1\b",body,re.I),{"h1":len(re.findall(r"<h1\b",body,re.I))}),
        "structure.h2_floor":check(len(h2s)>=settings["content"]["minimum_h2"],{"count":len(h2s)}),
        "structure.duplicate_block_names_forbidden":check(
            len(observed_blocks)==len(set(observed_blocks)),{"block_count":len(observed_blocks)}),
        "structure.section_ids_unique":check(len(sect_ids)==len(set(sect_ids)),{"section_count":len(sect_ids)}),
        "structure.required_blocks":check(set(required_blocks).issubset(observed_blocks),{"required":sorted(required_blocks)}),
        "structure.required_lists":check(set(observed_lists)==set(required_lists),{"required":sorted(required_lists)}),
        "table.canonical_classes":check(len(tables)==1 and
            set(values["global"]["canonical_table_classes"]).issubset(set(re.search(
                r'class="([^"]+)"',table[0]).group(1).split()))
            if len(tables)==1 and re.search(r'class="([^"]+)"',table[0]) else False,{"tables":len(tables)}),
        "table.minimum_rows":check(len(cells)>=settings["table"]["minimum_body_rows"],{"body_rows":len(cells)}),
        "table.compact_labels":check(all(word_count(x)<=values["table"]["header_maximum_words"] for x in headings) and
            all(word_count(row[0])<=values["table"]["first_column_maximum_words"] for row in cells),
            {"headers":headings,"first_column":[row[0] for row in cells]}),
        "table.compact_cells":check(all(word_count(x)<=values["table"]["other_cells_hard_maximum_words"]
            for row in cells for x in row[1:]),{"cells_checked":sum(len(row)-1 for row in cells)}),
        "heading.hard_length":check(all(len(x)<=values["heading"]["hard_h2_chars_max"] and
            word_count(x)<=values["heading"]["hard_h2_words_max"] for x in h2s),
            {"headings_checked":len(h2s)}),
        "structure.visible_test_marker_forbidden":check(
            not re.search(settings["visible_test_marker_regex"],text_only(body),re.I),{}),
        "structure.machine_status_word_forbidden":check(
            all(w.casefold() not in text_only(body).casefold() for w in settings["forbidden_machine_status_words"]),{}),
        "words.further_information_maximum":check(bool(further) and
            word_count(further_html)<=values["balance"]["further_information_maximum_words"],
            {"actual":word_count(further_html)}),
        "table.post_summary_policy":check(bool(post) and
            values["global"]["post_table_summary"]["words_min"] <= word_count(post.group(1)) <=
            values["global"]["post_table_summary"]["words_max"] and
            values["global"]["post_table_summary"]["sentences_min"] <= sentence_count <=
            values["global"]["post_table_summary"]["sentences_max"],
            {"words":word_count(post.group(1)) if post else 0,"sentences":sentence_count}),
        "links.further_information_position":check(
            len(re.findall(r'data-kmulti-link-role="further_information"',body))==1 and
            len(re.findall(r'data-kmulti-link-role="further_information"',further_html))==1,
            {"further_links":len(re.findall(r'data-kmulti-link-role="further_information"',further_html))}),
        "facts.trace_binding":check(bool(expected) and
            len(refs)==len(actual) and set(refs)==set(expected) and
            all(fid in expected and expected[fid]==sha for fid,sha in actual),
            {"visible_citations":len(actual),
             "unique_source_ids":len(set(refs)),
             "original_receipt_claim_ids":len(expected),
             "original_source_checked_once":True}),
        "facts.referenced_fact_exists":check(set(article.get("source_fact_ids",[]))==set(expected),
            {"fact_ids":len(expected)}),
        "words.hard_total_range":check(values['balance']['hard_total_words_min'] <=
            total_policy_words <= values['balance']['hard_total_words_max'],
            {"total":total_policy_words,"min":values['balance']['hard_total_words_min'],
             "max":values['balance']['hard_total_words_max']}),
        "words.section_range":check(bool(sec_lengths) and all(
            values['balance']['normal_h2_section_min_words'] <= x <=
            values['balance']['normal_h2_section_max_words'] for x in sec_lengths),
            {"counts":sec_lengths}),
        "words.section_balance_ratio":check(bool(sec_lengths) and min(sec_lengths)>0 and
            max(sec_lengths)/min(sec_lengths) <=
            values['balance']['normal_h2_longest_to_shortest_max_ratio'],
            {"counts":sec_lengths}),
        "words.main_text_minimum_ratio":check(total_policy_words>0 and
            sum(sec_lengths)/total_policy_words >=
            values['balance']['normal_h2_combined_minimum_ratio'],
            {"main_words":sum(sec_lengths),"total_words":total_policy_words}),
        "conclusion.hard_limits":check(bool(conclusion) and 1<=concl_count<=
            values['balance']['conclusion_maximum_paragraphs'] and
            conclusion_share<=values['balance']['conclusion_maximum_ratio'],
            {"paragraphs":concl_count,"ratio":conclusion_share}),
        "conclusion.type_minimum_ratio":check(bool(conclusion) and
            conclusion_share>=conclusion_minimum,
            {"ratio":conclusion_share,"minimum":conclusion_minimum}),
        "structure.intro_first":check(intro_first,{"first_p_is_intro":intro_first}),
        "structure.intro_structure":check(intro_first and
            settings['intro']['minimum_words'] <= intro_words <=
            settings['intro']['maximum_words'] and not re.search(r'<h[1-6]\b',intro.group(1))
            if intro else False,{"intro_words":intro_words}),
        "structure.adjacent_headings_forbidden":check(not adjacent_headings,{}),
        "structure.section_h2_exact_one":check(bool(post_h2) and all(
            len(re.findall(r'<h2\b',x,re.I))==1 for x in post_h2),
            {"non_table_sections":len(post_h2)}),
        "structure.section_paragraph_required":check(bool(post_h2) and all(
            len(re.findall(r'<p\b',x,re.I))>=1 for x in post_h2),
            {"non_table_sections":len(post_h2)}),
        "structure.text_between_headings_minimum":check(bool(sec_lengths) and
            all(x>=settings['headings']['minimum_words_between_headings'] for x in sec_lengths),
            {"section_word_counts":sec_lengths}),
        "heading.duplicate_normalized_forbidden":check(
            len(heading_normalized)==len(set(heading_normalized)),
            {"headings":len(heading_normalized)}),
        "table.required_for_comparison":check(valid_type not in ("Vergleich", "Produktvergleich") or len(tables)==1,
            {"article_type":valid_type,"tables":len(tables)}),
        "table.structure":check(len(tables)==1 and
            len(headings)>=settings['table']['minimum_columns'] and len(cells)>=
            settings['table']['minimum_body_rows'] and
            all(len(row)==len(headings) for row in cells),
            {"columns":len(headings),"body_rows":len(cells)}),
        "structure.html_balanced":check(html_balanced,{"unclosed":balance_parser.stack}),
        "structure.title_not_repeated_in_body":check(
            article['original_five_fields']['title'].casefold() not in plain_all,{}),
        "structure.required_blocks_nonempty":check(
            bool(intro) and bool(text_only(intro.group(1))) and
            all(bool(text_only(block)) for typ,block in section_rows
                if typ in required_blocks),
            {"required":sorted(required_blocks)}),
        "structure.section_order":check(observed_blocks==wanted_order,
            {"observed":observed_blocks,"expected":wanted_order}),
        "links.distributed_across_blocks":check(
            link_count_ok and None not in link_sections and
            len(set(link_sections))==required_link_count,{"actual":link_sections}),
        "links.not_clustered_at_end":check(
            link_count_ok and
            all(section!="further_information" for section,role in zip(link_sections,link_roles)
                if role!="further_information") and
            all(section=="further_information" for section,role in zip(link_sections,link_roles)
                if role=="further_information"),{"roles":link_roles,"sections":link_sections}),
        "surface.known_regression_patterns_forbidden":check(
            all(p.casefold() not in plain_all for p in
                settings['known_error_regression_patterns']),{}),
        "surface.known_unnatural_language_forbidden":check(
            all(p.casefold() not in plain_all for p in
                settings['known_language_regression_phrases']),{}),
        "table.presence_policy":check(len(tables)==1,{"table_count":len(tables)}),
        "intro.orientation_sentence":check(intro_first and
            values['intro_orientation']['first_sentence_minimum_words']<=first_words<=
            values['intro_orientation']['first_sentence_maximum_words'] and first_overlap,
            {"first_words":first_words,"target_overlap":first_overlap}),
        "heading.keyword_staccato_forbidden":check(
            all(n<=kw_cfg['significant_target_keyword_token_h2_occurrences_max']
                for n in kw_counts.values()),{"significant_target_counts":kw_counts}),
        "heading.phrase_family_repetition_forbidden":check(
            all(n<=kw_cfg['repeated_heading_lead_word_max']
                for n in lead_count.values()),{"heading_leads":dict(lead_count)}),
        "heading.grammatical_variety":check(
            all(n<=kw_cfg['repeated_heading_end_word_max']
                for n in end_count.values()),{"heading_endings":dict(end_count)}),
        "surface.non_template_language":check(
            not forbidden_generated,{"forbidden_generator_phrases":forbidden_generated}),
        "surface.repetition_forbidden":check(
            all(n==1 for n in repeated.values()),
            {"duplicate_sentence_count":sentence_duplicate_excess}),
        "surface.duplicate_sentence_ratio":check(
            sentence_duplicate_ratio<=settings['content']['maximum_duplicate_sentence_ratio'],
            {"actual_duplicate_ratio":sentence_duplicate_ratio}),
        "heading.semantic_duplicate_forbidden":check(
            not similar_pairs,{"near_duplicate_pairs":similar_pairs}),
    }

    # Complete the ALREADY-OWNED author-quality pass from the frozen Hab
    # rulebook. Read manuscript/claim/section structure once; do not run any
    # old engine or generate a second decision in the final WordPress owner.
    # Rules needing live WordPress, independent source approval or final
    # export evidence remain NOT_EXECUTED rather than receiving fake PASS.
    type_rule = original_type_rules
    source_by_id={r["fact_id"]:r for r in claims}
    trace_cfg=values["global"]["source_trace"]
    trace_tags=list(re.finditer(
        r'<span\b(?=[^>]*class="[^"]*ppm-source-trace\b)[^>]*>.*?</span>',
        body,re.S|re.I))
    trace_ids=set(refs)
    source_ids=set(source_by_id)
    invalid_ids=sorted(trace_ids-source_ids)
    block_by_name=dict(section_rows)
    if intro: block_by_name["intro"]=intro.group(1)
    factual_blocks=type_rule.get("fact_trace_required_blocks",[])
    missing_block_traces=[block for block in factual_blocks
        if block not in block_by_name or
        not re.search(r'<span\b[^>]*\bdata-fact-id="',block_by_name[block],re.I)]
    expected_title={r["fact_id"]:r.get("source_url","") for r in claims}
    all_sha=[r.get("retrieved_original_sha256","") for r in claims]
    trace_real=(len(trace_tags)>=len(claims) and not invalid_ids
        and all(r.get("source_retrieval_confirmed") is True for r in claims)
        and all(re.fullmatch(r"[0-9a-f]{64}",x) for x in all_sha)
        and all(len(set(x))>4 for x in all_sha)
        and not re.search(r'(?:dummy|placeholder|testquelle|beispielquelle)',
            " ".join(re.findall(r'data-source-title="([^"]+)"',body)),re.I))
    # Each prose unit supplies its own fact marker; a citation elsewhere in
    # the article cannot certify a different sentence. An unverified marker
    # is not an approved claim.
    prose_units=[]
    for m in re.finditer(r'<(?:p|li|td)\b[^>]*>.*?</(?:p|li|td)>',body,re.S|re.I):
        chunk=m.group(0)
        visible=text_only(chunk)
        if visible and len(visible.split())>=5:
            prose_units.append((chunk,visible,set(
                re.findall(r'data-fact-id="([^"]+)"',chunk))))
    # Distinguish claims invoking public authorities or concrete legal,
    # security and numeric facts from neutral instructions/formatting.
    # A missing marker on real authority claims is an author repair.
    # General semantic source adequacy stays with the original source owner.
    factual_cues=re.compile(
        r'\b(?:polizei|polizeiberatung|datenschutzaufsicht|'
        r'datenschutzbehörde|gesetzlich|unzulässig|zulässig|'
        r'behördlich|amtlich|grundsätzlich verboten|dürfen nicht|'
        r'darf nicht|verlangt|vorschreibt)\b',re.I)
    unsupported_units=[txt[:75] for _,txt,u in prose_units
        if not u and (factual_cues.search(txt) or
                      re.search(r'(?<!\w)\d+(?:[.,]\d+)?(?!\w)',txt))]
    number_errors=[]
    lexical_total=0
    lexical_supported=0
    for raw,visible,used in prose_units:
        facts=[source_by_id[uid] for uid in used if uid in source_by_id]
        if not facts:continue
        article_terms=signature(visible)
        source_terms=set().union(*(signature(
            fact.get("statement","")+" "+fact.get("evidence_text",""))
            for fact in facts))
        lexical_total+=1
        lexical_supported+=bool(article_terms & source_terms)
        support=" ".join(fact.get("statement","")+" "+
            fact.get("evidence_text","") for fact in facts)
        for n in re.findall(r'(?<![A-Za-zÄÖÜäöüß])\d+(?:[.,]\d+)?(?![A-Za-zÄÖÜäöüß])',visible):
            if n not in support:
                number_errors.append({"number":n,"unit":visible[:65]})
    selected_ids=set(article.get("source_fact_ids",[]))
    pack_coverage=(len(selected_ids & trace_ids)/len(selected_ids)
                   if selected_ids else 0.0)
    lexical_ratio=(lexical_supported/lexical_total if lexical_total else 0.0)
    # Title/heading checks share the existing original author's normalized
    # headings and sentence signatures; no second editorial pass.
    heading_filler={normalize_heading(x) for x in
        settings["headings"]["generic_or_technical_headings"]}
    content_heading_pairs=[(normalize_heading(re.search(
        r'<h2\b[^>]*>(.*?)</h2>',chunk,re.S|re.I).group(1)),signature(
        re.sub(r'<h2\b[^>]*>.*?</h2>'," ",chunk,flags=re.S|re.I)))
        for kind,chunk in normal_rows
        if re.search(r'<h2\b[^>]*>(.*?)</h2>',chunk,re.S|re.I)]
    # German compounds and inflections must not create false repairs:
    # Setarten/Set, prüfen/prüfe, Kameras/Kamera have matching stems.
    def heading_matches_its_section(head,section_terms):
        tokens=[t for t in normalize_heading(head).split()
                if len(t)>=3 and t not in sig_stops]
        expanded=[t for t in section_terms if len(t)>=3]
        return any(h[:3]==word[:3] for h in tokens for word in expanded)
    content_heading_pairs=[(normalize_heading(re.search(
        r'<h2\b[^>]*>(.*?)</h2>',chunk,re.S|re.I).group(1)),
        normalize_heading(re.sub(r'<h2\b[^>]*>.*?</h2>'," ",chunk,
                                 flags=re.S|re.I)).split())
        for kind,chunk in normal_rows
        if re.search(r'<h2\b[^>]*>(.*?)</h2>',chunk,re.S|re.I)]
    unrelated_headings=[head for head,terms in content_heading_pairs
        if head in heading_filler or not heading_matches_its_section(head,terms)]
    intent_tokens=signature(article["original_five_fields"]["title"]+
                            " "+article["original_five_fields"]["target_keyword"])
    relevant_headings=[head for head,_ in content_heading_pairs
        if signature(head)&intent_tokens]
    # A non-FAQ article has no FAQ direct-answer requirement. This follows
    # the already selected type, without changing the type or doing new SEO.
    table_cfg=values["table"]
    # Same existing table-value rule as all K-Multi portals; structural limits
    # remain the responsibility of the existing structure/minimum-rows rules.
    from portal_auto.kmulti_portal_entry import original_table_value_observations
    table_value_observations=original_table_value_observations(
        headings,cells,table_cfg["minimum_unique_content_token_ratio"])
    observed_table_value=table_value_observations["actual_pass"]
    # One frozen author submission already contains a unique type metadata
    # schema decision, validated by this author's transport entry.
    meta=article.get("type_metadata") or {}
    schema=type_rule.get("type_meta_schema",{})
    required_meta=schema.get("required",[])
    fields=schema.get("fields",{})
    meta_find=[]
    for name in required_meta:
        if name not in meta:meta_find.append("missing:"+name)
    for name,spec in fields.items():
        if name not in meta:continue
        val=meta[name]
        if spec.get("type")=="list":
            if (not isinstance(val,list) or
                len(val)<spec.get("min_items",0) or
                (spec.get("unique_items") and
                 len(set(str(v) for v in val))!=len(val))):
                meta_find.append("invalid:"+name)
        elif spec.get("type")=="string":
            if not isinstance(val,str) or len(val.strip())<spec.get("min_length",0):
                meta_find.append("invalid:"+name)
    def add_original(rule_id,passed,evidence):
        if rule_id in actual_hard:
            raise AuthoringBlocked("HAB_ORIGINAL_RULE_DUPLICATE_OWNER:"+rule_id)
        actual_hard[rule_id]=check(passed,evidence)

    # One pass over the factual units, selected headings, table and links.
    # Failed checks are returned to the responsible ORIGINAL author; unknown
    # external approval never becomes PASS.
    add_original("facts.trace_required",
        bool(claims) and len(refs)>=trace_cfg["minimum_count"] and
        not invalid_ids,
        {"markers":len(refs),"unknown_fact_ids":invalid_ids})
    add_original("facts.trace_required_blocks",not missing_block_traces,
        {"missing_blocks":missing_block_traces})
    add_original("facts.real_source_trace",trace_real,
        {"source_markers":len(trace_tags),"source_rows":len(claims),
         "verified_source_bytes":all(bool(x) for x in all_sha)})
    add_original("facts.visible_unit_fact_refs",not unsupported_units,
        {"untraced_unit_samples":unsupported_units[:12],
         "prose_units":len(prose_units)})
    add_original("facts.numeric_claim_supported",not number_errors,
        {"unsupported_numbers":number_errors[:12]})
    add_original("facts.fact_pack_coverage",
        pack_coverage>=float(settings["facts"]["required_selected_fact_coverage_ratio"]),
        {"ratio":pack_coverage,"selected":len(selected_ids),"used":len(trace_ids)})
    add_original("facts.trace_lexical_support",
        lexical_ratio>=float(settings["facts"]["minimum_trace_lexical_support_ratio"]),
        {"ratio":lexical_ratio,"scored_units":lexical_total})
    add_original("facts.runtime_fact_allowlist",
        bool(selected_ids) and trace_ids.issubset(selected_ids) and
        selected_ids.issubset(source_ids),
        {"used":sorted(trace_ids),"approved_for_draft":sorted(selected_ids),
         "source_approval_not_asserted":True})

    # Complete the original fact owner's cross-section decisions from the
    # SAME already-bound official source rows. They are trace/identity checks,
    # NOT a new semantic approval of every factual statement.
    conclusion_html=conclusion.group(1) if conclusion else ""
    conclusion_used=set(re.findall(r'data-fact-id="([^"]+)"',conclusion_html))
    outside_conclusion=body.replace(conclusion.group(0),"",1) if conclusion else body
    other_used=set(re.findall(r'data-fact-id="([^"]+)"',outside_conclusion))
    conclusion_claims=[]
    for p in re.findall(r'<p\b[^>]*>.*?</p>',conclusion_html,re.S|re.I):
        visible=text_only(p)
        if factual_cues.search(visible) or re.search(r'(?<!\w)\d+(?:[.,]\d+)?(?!\w)',visible):
            cited=set(re.findall(r'data-fact-id="([^"]+)"',p))
            if not cited or not cited.issubset(other_used):
                conclusion_claims.append({"paragraph":visible[:90],
                                          "referenced":sorted(cited)})
    add_original("facts.conclusion_no_new_untraced_facts",
        bool(conclusion) and not conclusion_claims and
        conclusion_used.issubset(other_used|source_ids),
        {"new_untraced_claims":conclusion_claims,
         "conclusion_refs":sorted(conclusion_used),
         "previously_traced_ids":sorted(other_used)})
    # The SOURCE owner froze the exact type and fact association BEFORE
    # writing. No editorial article-type or source decision is made here.
    type_binding=(source_row.get("portal_rulebook_id_after_research")
                  ==rulebook.get("typ_id") and
                  source_row.get("original_five_fields")==
                      article.get("original_five_fields"))
    add_original("facts.referenced_fact_type_allowed",
        type_binding and bool(source_ids) and
        selected_ids.issubset(source_ids),
        {"selected_original_type":valid_type,
         "same_source_owner_book":type_binding,
         "fact_ids":sorted(selected_ids)})
    # No supplier/brand option citation is claimed by these official
    # authority evidence rows. If a source ever asserts a product-option
    # label, it must be separately bound by the SAME source owner.
    labelled_options=re.findall(r'\bdata-source-option="([^"]+)"',body)
    publisher_names={}
    for span in trace_tags:
        fid=re.search(r'data-fact-id="([^"]+)"',span.group(0))
        label=re.search(r'data-source-title="([^"]+)"',span.group(0))
        if not fid or not label or fid.group(1) not in source_by_id:
            continue
        url=source_by_id[fid.group(1)]["source_url"]
        publisher_names.setdefault(url,set()).add(label.group(1))
    inconsistent_labels={
        url:sorted(names) for url,names in publisher_names.items()
        if len(names)!=1 or not next(iter(names)).strip()}
    add_original("facts.source_label_option_match",
        not labelled_options and bool(publisher_names) and
        not inconsistent_labels,
        {"option_specific_source_labels":labelled_options,
         "inconsistent_official_publisher_labels":inconsistent_labels,
         "source_url_count":len(publisher_names),
         "source_options_not_claimed":not bool(labelled_options)})
    # The original source owner already verified each cited official excerpt.
    # Reuse that ONE decision with exact citation IDs/hash binding; this
    # certifies referenced source facts, NOT every additional prose claim.
    source_receipt_rows=bool(source_by_id) and all(
        x.get("source_retrieval_confirmed") is True and
        isinstance(x.get("evidence_text"),str) and x["evidence_text"].strip() and
        isinstance(x.get("statement"),str) and x["statement"].strip() and
        bool(re.fullmatch(r"[0-9a-f]{64}",x.get("retrieved_original_sha256","")))
        for x in source_by_id.values())
    previously_verified_citations=(
        actual_hard["facts.trace_binding"]["pass"] and
        actual_hard["facts.real_source_trace"]["pass"] and
        actual_hard["facts.referenced_fact_exists"]["pass"])
    add_original("facts.referenced_fact_verified",
        source_receipt_rows and previously_verified_citations,
        {"original_source_receipt_verified":source_receipt_rows,
         "original_source_markers_bound":previously_verified_citations,
         "verified_official_fact_rows":len(source_by_id),
         "full_article_semantic_approval_claimed":False})


    add_original("type.metadata_schema",not meta_find,
        {"issues":meta_find,"type":valid_type})
    add_original("structure.faq_direct_answer",
        valid_type!="FAQ" or (intro is not None and
        policy_words(intro.group(1))>=settings["faq"]["direct_answer_minimum_words"]),
        {"selected_original_type":valid_type})
    add_original("heading.natural_concrete_section_language",
        not unrelated_headings,
        {"headings_not_supported_by_section":unrelated_headings})
    add_original("heading.intent_binding",bool(relevant_headings),
        {"relevant_headings":relevant_headings,"title_tokens":sorted(intent_tokens)})
    add_original("table.value_required_if_present",observed_table_value,
        {"table_rows":len(cells),"table_columns":len(headings),
         "actual_table_matrices":[{"headers":headings,"rows":cells}],
         "semantic_reader_value_pending_existing_source_owner":True,
         **table_value_observations})
    table_decision=article.get("table_decision")
    # Comparison tables are always required; an optional table additionally
    # needs the pre-writer's ORIGINAL explicit choice and rationale.
    optional_documented=(valid_type in ("Vergleich", "Produktvergleich") or (
        isinstance(table_decision,dict) and
        table_decision.get("choice")==table_cfg["optional_decision"]["include_value"]
        and isinstance(table_decision.get("rationale"),str)
        and len(table_decision["rationale"])>=
            table_cfg["optional_decision"]["rationale_minimum_chars"]))
    add_original("table.optional_decision_documented",optional_documented,
        {"table_required_by_type":valid_type in ("Vergleich", "Produktvergleich"),
         "optional_original_decision_present":isinstance(table_decision,dict)})
    placement_bad=[]
    for link,role,block in zip(links,link_roles,link_sections):
        if block is None or (role=="further_information" and
                            block!="further_information") or (
                            role!="further_information" and
                            block=="further_information"):
            placement_bad.append(role)
        # Real anchors must be within meaningful running paragraphs.
        section=block_by_name.get(block,"")
        if not any(link.group(0) in paragraph and
                   policy_words(re.sub(r'<a\b[^>]*>.*?</a>'," ",paragraph,
                                       flags=re.S|re.I))>=5
                   for paragraph in re.findall(r'<p\b[^>]*>.*?</p>',section,
                                               re.S|re.I)):
            placement_bad.append("detached:"+role)
    add_original("links.section_placement",
        not placement_bad and link_count_ok and len(links)==len(link_roles),
        {"misplaced_roles":placement_bad,"actual_blocks":link_sections})


    # Actual WordPress category *readback*, not a newly selected destination.
    # The original writer owns exact link text, href and role binding ONCE.
    # This is a snapshot check, not a claim that live WP HTTP was fetched now.
    wp_terms={c["slug"]:c for c in wp_category_readback["categories"]}
    parsed_links=[]
    for link in links:
        raw=link.group(0)
        href_match=re.search(r'\bhref="([^"]+)"',raw)
        role_match=re.search(r'\bdata-kmulti-link-role="([^"]+)"',raw)
        target=re.fullmatch(r'/category/([^/]+)/',href_match.group(1)) if href_match else None
        slug=target.group(1) if target else None
        bound=wp_terms.get(slug)
        label=htmllib.unescape(text_only(link.group(2)))
        parsed_links.append({"role":role_match.group(1) if role_match else None,
                             "slug":slug,"text":label,
                             "wp_id":bound["term_id"] if bound else None,
                             "canonical_label":bound["name"] if bound else None,
                             "exact":bool(bound) and label==bound["name"]})
    exact_pairs=(link_count_ok and all(x["exact"] for x in parsed_links))
    recorded_roles=set(required_link_roles)
    snapshot_roles_match=set(wp_category_readback.get("roles",required_link_roles))==recorded_roles
    roles_bound=(link_count_ok and link_roles_ok and snapshot_roles_match and
        {x["role"] for x in parsed_links}==recorded_roles and
        all(x["wp_id"] is not None for x in parsed_links))
    parent=[x for x in parsed_links if x["role"]=="parent_category"]
    assignment_slug=article["original_five_fields"]["category"]
    original_wp_category_bound=(len(parent)==1 and
        parent[0]["slug"]==assignment_slug and
        assignment_slug in wp_terms and
        wp_terms[assignment_slug]["term_id"]>=1)
    original_topic_mapping=(
        wp_category_readback.get("article_type_not_decided_by_category") is True and
        original_wp_category_bound)
    add_original("links.bound_pairs_exact",exact_pairs,
        {"original_wp_readback_categories":parsed_links,
         "names_must_equal_original_wordpress_names":True})
    add_original("links.registry_active",
        roles_bound and all(x["slug"] in wp_terms for x in parsed_links),
        {"frozen_original_snapshot_sha256":wp_category_readback["source_snapshot_sha256"],
         "source_batch_id":wp_category_readback["source_batch_id"],
         "historical_wp_term_ids":[x["wp_id"] for x in parsed_links],
         "no_fresh_live_http_verified":True})
    add_original("links.runtime_roles_bound",roles_bound,
        {"original_roles":sorted(recorded_roles),
         "observed_roles":sorted(x["role"] or "" for x in parsed_links)})
    # Metadata/parent-link identity is necessary, never sufficient for
    # semantic fit. Leave the existing HARD rule OPEN for the original
    # content QA owner; a provably invalid binding can already fail here.
    if not original_topic_mapping:
        add_original("wordpress.semantic_category_binding",False,
            {"original_category_slug":assignment_slug,
             "reason":"ORIGINAL_WP_BINDING_INVALID_RETURN_TO_CATEGORY",
             "type_not_redecided":True})

    if not set(actual_hard).issubset({x["id"] for x in hard}):
        raise AuthoringBlocked("HAB_HARD_SUBSET_RULE_ID_NOT_IN_ORIGINAL_CATALOG")
    ledger = [{"id":r["id"], "owner":r["owner"],
               "status": ("PASS" if actual_hard[r["id"]]["pass"] else "FAIL")
                         if r["id"] in actual_hard else "NOT_EXECUTED",
               "evidence":actual_hard[r["id"]]["evidence"] if r["id"] in actual_hard else None}
              for r in hard]
    counts={k:sum(r["status"]==k for r in ledger)
            for k in ("PASS","FAIL","NOT_EXECUTED")}
    if sum(counts.values())!=110:
        raise AuthoringBlocked("HAB_HARD_SUBSET_TOTAL_NOT_110")
    return {
        "contract":"KMULTI_HAB_ORIGINAL_HARD_RULE_PARTIAL_V1",
        "full_110_hard_rules_verified":False,
        "original_hard_rule_catalog_total":110,
        "actually_executed":counts["PASS"]+counts["FAIL"],
        "passed":counts["PASS"],
        "failed":counts["FAIL"],
        "not_executed":counts["NOT_EXECUTED"],
        "rules":ledger,
        "publish_allowed":False,
    }


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _compile_post_research_hab_jobs_OFFLINE_PROTOTYPE(batch, *, root=None, research_fixture=None):
    """Ausschliesslich OFFLINE-PROTOTYP fuer die Zeit NACH gemeinsamer Recherche.

    Nicht aus dem Start-Eingang aufrufen; es fehlt die echte abgeschlossene
    Recherche-Uebergabe. Die vorhandene Bridge fuehrt erst NACH dieser Weiche
    die EINE Portal-/Typ-Bindung durch
    und gibt das genau einmal gepruefte Regelbuch direkt mit aus.
    """
    # Entwicklungs-Probe NACH dem gemeinsamen Recherchegleis, niemals Produktion.
    neutral = prepare_shared_research(batch)
    expected = {
        "contract": "KMULTI_SYNTHETIC_RESEARCH_TEST_FIXTURE_V1",
        "status": "SYNTHETIC_NOT_REALLY_RESEARCHED",
        "source_batch_sha256": neutral["source_batch_sha256"],
        "item_count": len(neutral["items"]),
    }
    if research_fixture != expected:
        raise AuthoringBlocked("SHARED_RESEARCH_FIRST_OR_FIXTURE_REQUIRED")
    # Portal-/Textregel-Bindung wird ERST an dieser Weiche importiert.
    from hab_five_field_bridge import bind_hab_batch
    actual_root = Path(root).resolve() if root is not None else BINDINGS
    before = digest(batch)
    handoff = bind_hab_batch(batch, root=actual_root, include_rulebooks=True)
    if digest(batch) != before:
        raise AuthoringBlocked("INTAKE_CHANGED")
    rows = batch["items"]
    if len(handoff["bindings"]) != len(rows):
        raise AuthoringBlocked("BINDING_COUNT_MISMATCH")
    jobs = []
    for row, bound in zip(rows, handoff["bindings"]):
        rulebook = bound["rulebook"]
        rule_id = bound["rulebook_id"]
        if rulebook.get("portal") != "hab_und_bewahr" or rulebook.get("typ_id") != rule_id:
            raise AuthoringBlocked("RULEBOOK_PORTAL_OR_TYPE_WRONG")
        if rulebook.get("status") != "FACHREGELN_FREIGEGEBEN_WRITER_NOCH_NICHT_GETESTET":
            raise AuthoringBlocked("RULEBOOK_FACHSTATUS_UNEXPECTED")
        orig = rulebook.get("grundregeln_original_unveraendert") or {}
        values = orig.get("allgemeine_regelwerte_vollkopie") or {}
        catalog = orig.get("regelkatalog_vollkopie") or {}
        rules = rulebook.get("hab_verbindliche_regeln") or []
        if (values.get("balance", {}).get("hard_total_words_min") != 750 or
            values.get("balance", {}).get("hard_total_words_max") != 900 or
            not isinstance(catalog.get("rules"), list) or len(catalog["rules"]) != 117 or
            {r.get("id") for r in rules} != {
                "HAB_SACHLICHE_SICHERHEIT", "HAB_OPTIONALE_AMTLICHE_FUSSNOTENLINKS"
            }):
            raise AuthoringBlocked("APPROVED_FORMAT_OR_HAB_RULES_MISSING")
        if not isinstance(rulebook.get("verbindliche_typregeln"), dict):
            raise AuthoringBlocked("ARTICLE_TYPE_RULES_MISSING")
        if bound["plan_slot"] != row["plan_slot"] or bound["category_slug"] != row["category"]:
            raise AuthoringBlocked("BOUND_IDENTITY_MISMATCH")
        job = {
            "contract": "KMULTI_HAB_AUTHORING_JOB_V1",
            "status": "OFFLINE_DEMO_ONLY_RESEARCH_NOT_VERIFIED",
            "publish_allowed": False,
            "writer_can_run": False,
            "portal_id": "hab_und_bewahr",
            "original_five_fields": {k: row[k] for k in ("title", "target_keyword", "category", "article_type", "plan_slot")},
            "rulebook_id": rule_id,
            "rulebook": rulebook,
            "source_batch_sha256": batch["batch_sha256"],
            "sources_from_verified_research": None,
            "external_footnote_selection": [],
            "output_kind_after_full_quality_test": "WORDPRESS_DRAFT_ONLY",
        }
        job["job_sha256"] = digest(job)
        jobs.append(job)
    return {
        "contract": "KMULTI_HAB_AUTHORING_BATCH_V1",
        "status": "SYNTHETIC_POST_RESEARCH_DEMO_NOT_PRODUCTION",
        "publish_allowed": False,
        "writer_can_run": False,
        "source_intake_unchanged": True,
        "jobs": jobs,
    }


def prepare_authoring_jobs(batch, *, root=None, research_documents_by_slot=None,
                           verified_current_route=None):
    """Use the ORIGINAL shared research result at this EXISTING author handoff.

    One WordPress decision and one source owner. A factual-source excerpt
    receipt permits preparation of the original writer's editorial task; it
    DOES NOT approve the underlying facts, activate the production writer,
    bypass final QA or authorize a WordPress import.
    """
    if research_documents_by_slot is None:
        return prepare_shared_research(batch)
    receipt = research_documents_by_slot
    if not isinstance(receipt, dict) or receipt.get("contract") != (
            "KMULTI_HAB_ORIGINAL_SHARED_SOURCE_RECEIPT_V1"):
        return bind_existing_research(batch, research_documents_by_slot)
    if (not isinstance(batch, dict)
            or receipt.get("status") !=
                "ALL_ORIGINAL_SOURCE_EXCERPTS_MATCHED_SEMANTIC_APPROVAL_AND_WRITER_BLOCKED"
            or receipt.get("source_batch_sha256") != batch.get("batch_sha256")
            or receipt.get("item_count") != batch.get("item_count")
            or receipt.get("portal_id") != "hab_und_bewahr"
            or receipt.get("semantic_fact_approval") is not False
            or receipt.get("research_complete") is not False
            or receipt.get("writer_allowed") is not False
            or receipt.get("publish_allowed") is not False
            or verified_current_route is None):
        raise AuthoringBlocked("KMULTI_REAL_SOURCE_OR_ORIGINAL_ROUTE_MISSING")
    # The already existing Hab bridge reuses the one WordPress portal/type
    # decision. No new type selection and no Referenzsystem import.
    from hab_five_field_bridge import bind_hab_batch
    original_digest = digest(batch)
    bound = bind_hab_batch(batch, root=root, include_rulebooks=True,
                           verified_current_route=verified_current_route)
    actual_rows, original_rows, bindings = (receipt.get("items"),
        batch.get("items"), bound.get("bindings"))
    if (not isinstance(actual_rows, list) or not isinstance(original_rows, list)
            or not isinstance(bindings, list)
            or len(actual_rows) != len(original_rows) or
            len(bindings) != len(original_rows) or
            not original_rows or digest(batch) != original_digest):
        raise AuthoringBlocked("KMULTI_SHARED_RESEARCH_AUTHOR_IDENTITY_DRIFT")
    ids = verified_current_route.get("items")
    if not isinstance(ids, list) or len(ids) != len(original_rows):
        raise AuthoringBlocked("KMULTI_ORIGINAL_AUTHOR_ARTICLE_ID_MISSING")
    jobs = []
    for position, (row, facts, book, linked) in enumerate(
            zip(original_rows, actual_rows, bindings, ids)):
        evidence = facts.get("fact_rows") if isinstance(facts, dict) else None
        if (not isinstance(facts, dict) or facts.get("article_id") != linked.get("article_id")
                or facts.get("original_five_fields") != row
                or facts.get("portal_rulebook_id_after_research") != book.get("rulebook_id")
                or not isinstance(evidence, list) or len(evidence) < 3
                or any(not isinstance(fact,dict)
                        or fact.get("source_retrieval_confirmed") is not True
                        or not fact.get("retrieved_original_sha256")
                        or not fact.get("source_url") or not fact.get("statement")
                        for fact in evidence)):
            raise AuthoringBlocked("KMULTI_AUTHOR_FACT_SOURCE_OR_IDENTITY_INVALID:"+str(position))
        jobs.append({
            "contract":"KMULTI_HAB_AUTHORING_JOB_V1",
            "status":"EXISTING_AUTHOR_DRAFT_TASK_SOURCE_CAPTURED_QA_PENDING",
            "position":position, "article_id":facts["article_id"],
            "original_five_fields":dict(row),
            "portal_id":"hab_und_bewahr",
            "rulebook_id":book["rulebook_id"],
            "rulebook":book["rulebook"],
            "source_fact_rows":evidence,
            "source_batch_sha256":batch["batch_sha256"],
            "source_retrieval_confirmed":True,
            "fact_owner_semantic_approval":False,
            "draft_task_prepared":True,
            "writer_can_run":False,
            "publish_allowed":False
        })
        if book["rulebook_id"] == "HAB_PRODUKTVERGLEICH":
            jobs[-1]["product_package"] = facts["product_package"]
            jobs[-1]["type_metadata"] = {
                "comparison_targets": [m["name"] for m in facts["product_package"]["products"]],
                "comparison_criteria": list(facts["product_package"]["criteria"])}
    return {
        "contract":"KMULTI_HAB_AUTHORING_BATCH_V1",
        "status":"EXISTING_AUTHOR_TASKS_ATTACHED_TO_REAL_RESEARCH_NOT_RELEASED",
        "portal_id":"hab_und_bewahr",
        "source_batch_sha256":batch["batch_sha256"],
        "item_count":len(jobs),
        "jobs":jobs,
        "new_research_performed":False,
        "article_type_decided_again":False,
        "writer_can_run":False,
        "author_draft_tasks_prepared":True,
        "full_qa_approved":False,
        "publish_allowed":False
    }


def require_verified_writer_readiness(jobs):
    """Der echte Schreiber darf nicht durch blosses Laden von Regeln freigegeben werden."""
    if not isinstance(jobs, dict) or jobs.get("contract") != "KMULTI_HAB_AUTHORING_BATCH_V1":
        raise AuthoringBlocked("WRITER_BATCH_NOT_VERIFIED")
    raise AuthoringBlocked(
        "REAL_RESEARCH_FULL_WRITER_LANGUAGETOOL_AND_WP_DRAFT_QA_NOT_READY"
    )


def handoff_hobby_research_to_authoring(worker_handoff, research_handoff):
    """Join two EXISTING owner receipts after research, without deciding types.

    Only the original K-Multi portal entry sets the five Hobby book paths.
    Only the existing shared research owner can ultimately approve evidence.
    This is an identity-preserving, non-writing queue, NEVER a research PASS.
    """
    from copy import deepcopy

    if not isinstance(worker_handoff, dict) or (
            worker_handoff.get("contract") != "KMULTI_SINGLE_UPLOAD_WORKER_HANDOFF_V1"
            or worker_handoff.get("status") != "WAITING_FOR_SHARED_RESEARCH_OWNER"
            or worker_handoff.get("portal_id") != "hobby_depot"):
        raise AuthoringBlocked("HOBBY_ORIGINAL_WORKER_HANDOFF_REQUIRED")
    if not isinstance(research_handoff, dict) or (
            research_handoff.get("contract") != "KMULTI_EXISTING_RESEARCH_HANDOFF_V1"
            or research_handoff.get("status") !=
            "EXISTING_RESEARCH_BOUND_NEEDS_UPSTREAM_QA_AUTHORITY"):
        raise AuthoringBlocked("HOBBY_EXISTING_SHARED_RESEARCH_RECEIPT_REQUIRED")
    if (worker_handoff.get("source_batch_sha256") !=
            research_handoff.get("source_batch_sha256")):
        raise AuthoringBlocked("HOBBY_SOURCE_BATCH_CHANGED_BETWEEN_OWNERS")
    if (worker_handoff.get("research_confirmed") is not False or
            worker_handoff.get("writer_allowed") is not False or
            worker_handoff.get("publish_allowed") is not False or
            research_handoff.get("writer_can_run") is not False or
            research_handoff.get("publish_allowed") is not False or
            research_handoff.get("portal_text_rules_loaded") is not False or
            research_handoff.get("new_source_quality_decision") is not False):
        raise AuthoringBlocked("HOBBY_RESEARCH_OR_WRITER_PREMATURE_APPROVAL")
    workers = worker_handoff.get("workers")
    sources = research_handoff.get("items")
    if (not isinstance(workers, list) or not isinstance(sources, list) or
            len(workers) == 0 or len(workers) != len(sources) or
            worker_handoff.get("item_count") != len(workers)):
        raise AuthoringBlocked("HOBBY_RESEARCH_WORKER_COUNT_MISMATCH")
    result = []
    slots = set()
    # Existing MINI/WordPress assignment is final. Attach the matching rule
    # sources ONCE at this already-existing handoff; never select a type again.
    # Attachment does not approve research, execute rules or release a writer.
    source_root = Path(__file__).resolve().parents[1]
    shared_book = None
    attached_type_books = {}
    for position, (worker, source) in enumerate(zip(workers, sources)):
        if not isinstance(worker, dict) or not isinstance(source, dict):
            raise AuthoringBlocked("HOBBY_RESEARCH_WORKER_ROW_INVALID")
        fields = worker.get("original_five_fields")
        original = source.get("original_five_fields")
        if (not isinstance(fields, dict) or len(fields) != 5 or
                fields != original or source.get("position") != position or
                source.get("status") != "EXISTING_RESEARCH_RECEIVED_NOT_REVALIDATED"):
            raise AuthoringBlocked("HOBBY_FROZEN_FIVE_FIELD_IDENTITY_MISMATCH")
        slot = fields.get("plan_slot")
        if not isinstance(slot, str) or slot in slots:
            raise AuthoringBlocked("HOBBY_DUPLICATE_OR_MISSING_SLOT")
        slots.add(slot)
        original_document = source.get("research_document")
        if (not isinstance(original_document, dict) or
                original_document.get("article_id") != slot):
            raise AuthoringBlocked("HOBBY_RESEARCH_RECEIPT_SLOT_MISMATCH")
        if (worker.get("portal_id") != "hobby_depot" or
                worker.get("research_worker") != "SHARED_FACTS_OWNER" or
                worker.get("rulebook_load_allowed") is not False or
                worker.get("writer_allowed") is not False):
            raise AuthoringBlocked("HOBBY_EDITORIAL_GATE_BYPASS")
        book_path = worker.get("portal_rulebook_file_after_research")
        shared_path = worker.get("shared_hobby_rules_file_after_research")
        rule_id = worker.get("portal_rulebook_id_after_research")
        # Never compute a new type by title, category or keyword; these paths
        # were already chosen exactly once at the original K-Multi entry.
        if (not isinstance(rule_id, str) or
                book_path != "offline_rules/portal_bindings/hobby_depot/regelbuecher/" + rule_id + ".json" or
                shared_path != "offline_rules/portal_bindings/hobby_depot/regelbuecher/05_GEMEINSAME_REGELN.json"):
            raise AuthoringBlocked("HOBBY_ORIGINAL_RULEBOOK_PATH_MISMATCH")
        if shared_book is None:
            shared_book = json.loads((source_root / shared_path).read_text(encoding="utf-8"))
            if (shared_book.get("portal_id") != "hobby_depot" or
                    shared_book.get("status") != "EDITORIAL_DRAFT_ONLY_NOT_RUNTIME_APPROVED" or
                    len(shared_book.get("shared_rules", [])) != 12):
                raise AuthoringBlocked("HOBBY_SHARED_RULE_SOURCE_NOT_ORIGINAL")
        if rule_id not in attached_type_books:
            own_book = json.loads((source_root / book_path).read_text(encoding="utf-8"))
            if (own_book.get("portal_id") != "hobby_depot" or
                    own_book.get("wordpress_article_type") != fields["article_type"] or
                    own_book.get("hobby_rulebook_id") != rule_id or
                    own_book.get("original_wordpress_type_is_authority") is not True or
                    own_book.get("shared_hobby_policy_ref") != "05_GEMEINSAME_REGELN.json" or
                    own_book.get("status") != "HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED"):
                raise AuthoringBlocked("HOBBY_EXISTING_TYPE_RULE_SOURCE_MISMATCH")
            attached_type_books[rule_id] = own_book
        result.append({
            "position": position,
            "article_id": worker["article_id"],
            "original_five_fields": deepcopy(fields),
            "research_document_digest": source["research_document_digest"],
            "research_owner_receipt_status": source["status"],
            "rulebook_id_after_research": rule_id,
            "rulebook_file_after_research": book_path,
            "shared_hobby_rules_file_after_research": shared_path,
            "existing_type_rulebook_source": deepcopy(attached_type_books[rule_id]),
            "rulebook_source_attached_only": True,
            "rulebooks_loaded": False,
            "research_quality_certified": False,
            "writer_can_run": False,
            "publish_allowed": False,
        })
    return {
        "contract": "KMULTI_HOBBY_POST_RESEARCH_AUTHORING_QUEUE_V1",
        "status": "RESEARCH_DOCUMENTS_RECEIVED_WAITING_OWNER_FACT_QA_AND_RULEBOOK_APPROVAL",
        "portal_id": "hobby_depot",
        "source_batch_sha256": worker_handoff["source_batch_sha256"],
        "item_count": len(result),
        "existing_shared_hobby_rulebook_source_once": deepcopy(shared_book),
        "rulebook_sources_attached_only": True,
        "source_quality_decided_again": False,
        "article_type_decided_again": False,
        "rulebooks_loaded": False,
        "writer_can_run": False,
        "publish_allowed": False,
        "jobs": result,
    }


def validate_current_hab_author_draft_preflight(package, author_draft,
                                                original_real_source_receipt,
                                                *,registry_path, require_editorial_style=True,
                                                enforce_hab_hard_subset=True):
    """EXISTING K-Multi author-owner entry: real draft presence/identity proof.

    Authors may submit a manuscript after the source-owner evidence capture.
    For current full-length Hab articles the editorial Merksatz format gate is
    now ON by default; historical baseline regression can opt out explicitly.
    FAQ/short report exceptions require their own future type-owner binding.
    This owner verifies *transport identity* and baseline structural limits,
    but deliberately does NOT assert independent semantic source approval,
    real LT68 or full 110-HARD Hab checks. Those stay separate original owners.
    """
    from html.parser import HTMLParser
    import html as htmllib
    from pathlib import Path
    import re
    import hashlib
    from portal_auto.kmulti_portal_entry import verify_source,load_registry,build_worker_handoff
    route=verify_source(package,load_registry(Path(registry_path)))
    if route['portal_id']!='hab_und_bewahr':
        raise AuthoringBlocked('HAB_DRAFT_PORTAL_WRONG')
    workers=build_worker_handoff(route)
    if (not isinstance(original_real_source_receipt,dict) or
        original_real_source_receipt.get('contract')!='KMULTI_HAB_ORIGINAL_SHARED_SOURCE_RECEIPT_V1' or
        original_real_source_receipt.get('status')!=
        'ALL_ORIGINAL_SOURCE_EXCERPTS_MATCHED_SEMANTIC_APPROVAL_AND_WRITER_BLOCKED' or
        original_real_source_receipt.get('source_batch_sha256')!=route['source_batch_sha256'] or
        original_real_source_receipt.get('item_count')!=workers['item_count'] or
        original_real_source_receipt.get('writer_allowed') is not False or
        original_real_source_receipt.get('semantic_fact_approval') is not False):
        raise AuthoringBlocked('REAL_SOURCE_RECEIPT_NOT_ORIGINAL_OR_PREMATURE_APPROVAL')
    if (not isinstance(author_draft,dict) or
        author_draft.get('contract')!='KMULTI_HAB_AUTHOR_DRAFT_V1' or
        author_draft.get('status') not in (
            'THREE_MANUALLY_AUTHORED_CHATS_DRAFTS_NOT_KMULTI_PRODUCTION_RELEASE',
            'KMULTI_AUTHOR_MANUSCRIPT_SUBMITTED_NOT_PRODUCTION_RELEASE') or
        author_draft.get('source_batch_sha256')!=route['source_batch_sha256'] or
        author_draft.get('publish_allowed') is not False or
        author_draft.get('full_hab_110_hard_rules_verified') is not False or
        author_draft.get('real_languagetool_verified') is not False or
        author_draft.get('independent_source_fact_approval_verified') is not False):
        raise AuthoringBlocked('AUTHOR_DRAFT_NOT_FROZEN_OR_FALSE_RELEASE')
    if author_draft.get('real_source_receipt_sha256') is None:
        raise AuthoringBlocked('AUTHOR_SOURCE_RECEIPT_HASH_MISSING')
    receipt_sha=hashlib.sha256((json.dumps(original_real_source_receipt,
        ensure_ascii=False,indent=2)+'\n').encode('utf-8')).hexdigest()
    if author_draft['real_source_receipt_sha256']!=receipt_sha:
        raise AuthoringBlocked('AUTHOR_SOURCE_RECEIPT_HASH_CHANGED')
    rows=author_draft.get('articles')
    if not isinstance(rows,list) or len(rows)!=workers['item_count']:
        raise AuthoringBlocked('AUTHOR_DRAFT_COUNT_INCOMPLETE')
    original_receipts=original_real_source_receipt.get('items')
    if not isinstance(original_receipts,list) or len(original_receipts)!=len(rows):
        raise AuthoringBlocked('REAL_SOURCE_ARTICLE_COUNT_CHANGED')

    class Shape(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.words=[];self.skip=0;self.h1=0;self.h2=0
            self.article_open=0;self.article_close=0;self.table=0
            self.internal_links=[];self.source_trace=[];self.paragraphs=0
            self.section_count=0;self.table_rows=0;self.table_cells=0;self.bad=False
        def handle_starttag(self,t,attrs):
            a=dict(attrs)
            if t in ('table','h2'):self.skip+=1
            if t=='article':self.article_open+=1
            if t=='section':self.section_count+=1
            if t=='p':self.paragraphs+=1
            if t=='h1':self.h1+=1
            if t=='h2':self.h2+=1
            if t=='table':
                self.table+=1
                if not {'system-129-table','comparison-table'}.issubset(
                    set((a.get('class') or '').split())):self.bad=True
            if t=='tr':self.table_rows+=1
            if t in ('td','th'):self.table_cells+=1
            if t=='a':
                href=a.get('href','')
                self.internal_links.append(href)
            if t=='span' and 'ppm-source-trace' in (a.get('class') or '').split():
                self.source_trace.append((a.get('data-fact-id'),a.get('data-source-hash'),
                    a.get('data-source-title')))
        def handle_endtag(self,t):
            if t in ('table','h2'):self.skip=max(0,self.skip-1)
            if t=='article':self.article_close+=1
        def handle_data(self,v):
            if self.skip==0:self.words.append(v)
        def total(self):return len(' '.join(self.words).split())

    # Original WordPress category readback is already frozen and approved
    # upstream. Reuse it ONCE for the entire original author batch; never
    # query WordPress again or make new category/type decisions.
    readback=json.loads((BINDINGS/'HAB_FROZEN_WP_CATEGORY_READBACK.json').read_text(encoding='utf-8'))
    # Use ALL unchanged existing WordPress categories from ONE frozen original
    # export. The former fixed 13-item selection rejected valid old categories.
    # Validate the source and actual rows, not a magic number of selected terms.
    categories=readback.get('categories')
    if (readback.get('contract')!='KMULTI_HAB_FROZEN_WORDPRESS_CATEGORIES_V1'
            or readback.get('source_snapshot_complete') is not True
            or readback.get('category_tree_complete') is not True
            or readback.get('read_only') is not True
            or readback.get('live_http_reverified') is not False
            or not isinstance(categories,list) or not categories
            or readback.get('source_category_count')!=len(categories)
            or not isinstance(readback.get('source_snapshot_sha256'),str)
            or re.fullmatch(r'[a-f0-9]{64}',readback['source_snapshot_sha256']) is None
            or not isinstance(readback.get('category_structure_sha256'),str)
            or re.fullmatch(r'[a-f0-9]{64}',readback['category_structure_sha256']) is None
            or not isinstance(readback.get('source_file_sha256'),str)
            or re.fullmatch(r'[a-f0-9]{64}',readback['source_file_sha256']) is None
            or not all(isinstance(c,dict) and
                isinstance(c.get('slug'),str) and c['slug'] and
                isinstance(c.get('name'),str) and c['name'] and
                htmllib.unescape(c['name'])==c['name'] and
                type(c.get('term_id')) is int and c['term_id']>=1
                for c in categories)
            or len({c['slug'] for c in categories})!=len(categories)
            or len({c['term_id'] for c in categories})!=len(categories)
            or readback.get('category_rows_sha256')!=hashlib.sha256(
                json.dumps(categories,sort_keys=True,ensure_ascii=False,
                separators=(',',':')).encode('utf-8')).hexdigest()):
        raise AuthoringBlocked('HAB_FROZEN_WORDPRESS_CATEGORY_SOURCE_RECEIPT_INVALID')
    status=[]
    original_author_rule_repairs=[]
    for i,(row,worker,source_row) in enumerate(zip(rows,workers['workers'],original_receipts)):
        if (not isinstance(row,dict) or row.get('article_id')!=worker['article_id'] or
            row.get('article_id')!=source_row.get('article_id') or
            row.get('original_five_fields')!=worker['original_five_fields'] or
            source_row.get('original_five_fields')!=worker['original_five_fields'] or
            row.get('author_status') not in (
                'MANUSCRIPT_PRESENT_4_REAL_SOURCE_TRACES_LANGUAGETOOL_AND_FULL_QA_OPEN',
                'MANUSCRIPT_PRESENT_REAL_SOURCE_TRACES_LANGUAGETOOL_AND_FULL_QA_OPEN')):
            raise AuthoringBlocked('AUTHOR_DRAFT_ORIGINAL_ARTICLE_IDENTITY_MISMATCH:'+str(i))
        body=row.get('html')
        if not isinstance(body,str) or not body.strip():
            raise AuthoringBlocked('AUTHOR_DRAFT_BODY_MISSING:'+str(i))
        s=Shape();s.feed(body)
        if (s.article_open!=1 or s.article_close!=1 or s.h1 or s.h2<4 or
            s.table!=1 or s.table_rows<5 or s.table_cells<15 or
            s.section_count<5 or s.paragraphs<10 or s.bad):
            raise AuthoringBlocked('AUTHOR_DRAFT_BASIC_STRUCTURE_UNSUITABLE:'+str(i))
        if not 750<=s.total()<=900:
            raise AuthoringBlocked('AUTHOR_DRAFT_WORD_RANGE_750_TO_900_NOT_MET:'+str(i)+':'+str(s.total()))
        # Link structure is checked only by the original rule owner below.
        # Current Hab rulebooks require one metadata schema, explicit section
        # blocks and lists for the preselected type. These are authoring-owner
        # checks, NOT the full 110 independent hard-rule content/WordPress gate.
        kind=row['original_five_fields']['article_type']
        meta=row.get('type_metadata')
        # Read the already selected original type exactly once. In particular,
        # Anleitung has its own six-field schema: never pass it as Vergleich.
        assigned = worker.get('portal_rulebook_id_after_research')
        manifest = json.loads((BINDINGS/'BINDING_MANIFEST.json').read_text(encoding='utf-8'))
        candidates = [x for x in manifest['accepted_types'] if x['type_id']==assigned]
        if len(candidates)!=1:
            raise AuthoringBlocked('HAB_HARD_RULEBOOK_ORIGINAL_BINDING_MISSING:'+str(i))
        rulebook=json.loads((BINDINGS/candidates[0]['file']).read_text(encoding='utf-8'))
        if rulebook.get('typ_id')!=assigned:
            raise AuthoringBlocked('HAB_HARD_RULEBOOK_ID_DRIFT:'+str(i))
        package_rules=rulebook['typspezifische_originalregeln_vollkopie'].get(kind)
        if not isinstance(package_rules,dict):
            raise AuthoringBlocked('HAB_AUTHOR_TYPE_RULES_MISSING:'+str(i))
        type_rules=package_rules.get('rules',package_rules)
        schema=type_rules.get('type_meta_schema',{})
        fields=schema.get('required')
        specs=schema.get('fields',{})
        if (not isinstance(fields,list) or not fields or
                not isinstance(specs,dict) or
                not isinstance(meta,dict) or set(meta)!=set(fields) or
                set(fields)!=set(specs)):
            raise AuthoringBlocked('HAB_AUTHOR_TYPE_METADATA_MISSING_OR_WRONG:'+str(i))
        for key in fields:
            spec=specs[key]
            value=meta[key]
            if spec.get('type')=='string':
                if not isinstance(value,str) or len(value.strip())<spec.get('min_length',1):
                    raise AuthoringBlocked('HAB_AUTHOR_DECISION_GOAL_INVALID:'+str(i))
            elif spec.get('type')=='list':
                if (not isinstance(value,list) or len(value)<spec.get('min_items',1) or
                        not all(isinstance(z,str) and len(z.strip())>=3 for z in value) or
                        (spec.get('unique_items') and len(set(value))!=len(value))):
                    raise AuthoringBlocked('HAB_AUTHOR_TYPE_LIST_INVALID:'+key+':'+str(i))
            else:
                raise AuthoringBlocked('HAB_AUTHOR_TYPE_RULES_MISSING:'+str(i))
        required_blocks=set(type_rules.get('required_blocks',[])) | {'table'}
        required_lists=set(type_rules.get('required_lists',[]))
        if not required_blocks or not required_lists:
            raise AuthoringBlocked('HAB_AUTHOR_TYPE_RULES_MISSING:'+str(i))
        observed_blocks=re.findall(r'data-kmulti-block="([^"]+)"',body)
        if not required_blocks.issubset(set(observed_blocks)):
            raise AuthoringBlocked('HAB_AUTHOR_APPROVED_TYPE_BLOCKS_MISSING:'+str(i))
        list_names=re.findall(r'<ul\b[^>]*data-kmulti-list="([^"]+)"',body)
        if set(list_names)!=required_lists or len(list_names)!=len(required_lists):
            raise AuthoringBlocked('HAB_AUTHOR_APPROVED_TYPE_LISTS_MISSING:'+str(i))
        section_ids=re.findall(r'<section\b[^>]*\bid="([^"]+)"',body)
        if len(section_ids)!=len(set(section_ids)) or len(section_ids)!=s.section_count:
            raise AuthoringBlocked('HAB_AUTHOR_DUPLICATE_OR_UNBOUND_SECTION_ID:'+str(i))
        part=re.search(r'<section\b(?=[^>]*data-kmulti-block="conclusion")[^>]*>(.*?)</section>',body,re.S)
        if not part:
            raise AuthoringBlocked('HAB_AUTHOR_CONCLUSION_MISSING:'+str(i))
        clean=re.sub(r'<h2[^>]*>.*?</h2>',' ',part.group(1),flags=re.S)
        clean=re.sub('<[^>]+>',' ',clean)
        concluding=len(clean.split())
        required_ratio=type_rules['conclusion_min_ratio']
        if concluding/s.total()<required_ratio:
            raise AuthoringBlocked('HAB_AUTHOR_TYPE_CONCLUSION_RATIO_TOO_LOW:'+str(i))
        if not re.search(r'<h2>Weiterführende Informationen</h2>',body):
            raise AuthoringBlocked('HAB_AUTHOR_FURTHER_INFORMATION_HEADING_MISSING:'+str(i))
        summary=re.search(r'</table>\s*<p>(.*?)</p>',body,re.S)
        if not summary or not 12<=len(re.sub('<[^>]+>',' ',summary.group(1)).split())<=35:
            raise AuthoringBlocked('HAB_AUTHOR_TABLE_SUMMARY_REQUIRED_12_TO_35:'+str(i))
        traces={r['fact_id']:r['retrieved_original_sha256']
                for r in source_row.get('fact_rows',[])}
        if (len(traces)!=len(source_row.get('fact_rows',[])) or
            len(s.source_trace)<len(traces) or
            {a for a,b,c in s.source_trace}!=set(traces) or
            any(a not in traces or traces[a]!=b or not c
                for a,b,c in s.source_trace)):
            raise AuthoringBlocked('AUTHOR_DRAFT_SOURCE_TRACE_BINDING_INVALID:'+str(i))
        if set(row.get('source_fact_ids',[]))!=set(traces):
            raise AuthoringBlocked('AUTHOR_DRAFT_FACT_IDS_DRIFT:'+str(i))
        if set(row.get('source_reference_urls',[])) != {
                f['source_url'] for f in source_row['fact_rows']}:
            raise AuthoringBlocked('AUTHOR_DRAFT_OFFICIAL_SOURCE_URLS_DRIFT:'+str(i))
        # Single existing authoring owner: trial editorial format gate, no second QA owner.
        editorial_style = inspect_hab_editorial_style(
            body, require_merksatz=require_editorial_style)
        # Reuse the same bound book for hard rules; do not decide type again.
        actual_hard=inspect_hab_original_hard_subset(
            row,source_row,rulebook=rulebook,required_blocks=required_blocks,
            required_lists=required_lists,wp_category_readback=readback)
        # Retain mandatory ingress refusals using the central receipts,
        # including historical partial-QA tests. Do not evaluate links again.
        link_results={r['id']:r['status'] for r in actual_hard['rules']
                      if r['id'].startswith('links.')}
        if any(link_results.get(k)!='PASS' for k in
                ('links.visible_exact','links.relative_internal_only')):
            raise AuthoringBlocked('AUTHOR_DRAFT_THREE_INTERNAL_LINKS_INVALID:'+str(i))
        if link_results.get('links.required_roles')!='PASS':
            raise AuthoringBlocked('HAB_AUTHOR_ORIGINAL_THREE_LINK_ROLES_MISSING:'+str(i))
        # The original author is the ONE repair owner. Accumulate ALL article
        # issues from the SAME content pass before requesting one correction.
        if enforce_hab_hard_subset and actual_hard['failed']>0:
            original_author_rule_repairs.append({
                'article_id':row['article_id'],
                'plan_slot':row['original_five_fields']['plan_slot'],
                'rule_ids':[x['id'] for x in actual_hard['rules']
                            if x['status']=='FAIL'],
                'findings':[{'rule_id':x['id'],'evidence':x['evidence']}
                            for x in actual_hard['rules']
                            if x['status']=='FAIL']})
        status.append({'article_id':row['article_id'],
            'original_article_type':row['original_five_fields']['article_type'],
            'word_count_excluding_tables_and_h2':s.total(),
            'original_source_traces':len(s.source_trace),
            'original_source_hashes_preserved':True,
            'internal_links_in_draft':len(s.internal_links),
            'draft_html_sha256':hashlib.sha256(body.encode('utf-8')).hexdigest(),
            'editorial_safety_style_format_only':editorial_style,
            'original_hab_110_partial':actual_hard,
            'language_tool_performed':False,'all_110_hab_hard_rules_performed':False,
            'wordpress_import_approved':False})
    # One original author decision for the WHOLE batch: reject recycled
    # introductions across separate articles. The same existing content
    # receipt is extended before its single consolidated repair handback.
    intro_vocab=[]
    for raw_article in rows:
        match=re.search(r'<p\b[^>]*data-kmulti-block="intro"[^>]*>(.*?)</p>',
                        raw_article['html'],re.S|re.I)
        plain=re.sub(r'<[^>]+>', ' ',match.group(1) if match else '')
        intro_vocab.append(set(re.findall(r'[a-zäöüß]{4,}',plain.casefold())))
    maximum_intro_similarity=0.55
    similarities=[]
    for first in range(len(intro_vocab)):
        for second in range(first+1,len(intro_vocab)):
            x,y=intro_vocab[first],intro_vocab[second]
            similarities.append({
                'a':first,'b':second,
                'ratio':len(x&y)/len(x|y) if x|y else 1.0})
    for i,author_row in enumerate(status):
        ledger=author_row['original_hab_110_partial']
        matches=[rule for rule in ledger['rules']
                 if rule['id']=='surface.intro_similarity']
        if len(matches)!=1 or matches[0]['status']!='NOT_EXECUTED':
            raise AuthoringBlocked('HAB_ORIGINAL_BATCH_INTRO_OWNER_DUPLICATED')
        relevant=[pair for pair in similarities if pair['a']==i or pair['b']==i]
        bad=[pair for pair in relevant
             if pair['ratio']>maximum_intro_similarity]
        matches[0]['status']='FAIL' if bad else 'PASS'
        matches[0]['evidence']={
            'checked_article_pairs':relevant,
            'maximum_original_similarity':maximum_intro_similarity}
        ledger['actually_executed']+=1
        ledger['not_executed']-=1
        ledger['failed' if bad else 'passed']+=1
        if bad and enforce_hab_hard_subset:
            entry=next((p for p in original_author_rule_repairs
                        if p['article_id']==author_row['article_id']),None)
            if entry is None:
                entry={'article_id':author_row['article_id'],
                       'plan_slot':rows[i]['original_five_fields']['plan_slot'],
                       'rule_ids':[],'findings':[]}
                original_author_rule_repairs.append(entry)
            entry['rule_ids'].append('surface.intro_similarity')
            entry['findings'].append({
                'rule_id':'surface.intro_similarity',
                'evidence':matches[0]['evidence']})

    if original_author_rule_repairs:
        # A single actionable owner handback for all articles; no re-run of
        # already completed quality decisions and no partial silent approval.
        raise AuthoringBlocked('HAB_ORIGINAL_HARD_SUBSET_FAILED:'+
            json.dumps(original_author_rule_repairs,ensure_ascii=False,
                       sort_keys=True,separators=(',',':')))
    return {'contract':'KMULTI_HAB_ORIGINAL_AUTHOR_DRAFT_PREFLIGHT_V1',
        'status':'THREE_REAL_TEXT_DRAFTS_AND_SOURCE_TRACES_PASS_NOT_FINAL_QA',
        'source_batch_sha256':route['source_batch_sha256'],
        'article_count':len(status),'items':status,
        'source_owner_record_reused_not_queried_again':True,
        'fact_owner_semantic_approval':False,'full_hab_quality_approved':False,
        'language_tool_performed':False,'writer_release_ready':False,
        'word_press_import_file_created':False,'publish_allowed':False}

def author_preflight_with_repair(
        original_wordpress_package, current_draft, original_source_receipt, *,
        registry_path, repair_author, max_retries=3):
    """Retry only the existing Hab AUTHOR preflight at the same owner.

    The callback must be the actual K-Multi author/repair owner, never an
    automatic source-approval, fake QA signer, or legacy Referenzsystem code path.
    Repeated repairs never change the original WordPress source; the existing
    original validator checks identities, rulebook, formatting and source
    traces on EVERY attempt. A preflight pass does not release an article.
    """
    from copy import deepcopy
    if not callable(repair_author):
        raise AuthoringBlocked("KMULTI_REPAIR_AUTHOR_CALLBACK_REQUIRED")
    if not isinstance(max_retries, int) or not (1 <= max_retries <= 10):
        raise AuthoringBlocked("KMULTI_REPAIR_RETRY_BOUND_INVALID")
    draft = deepcopy(current_draft)
    observed = []
    # Immutable WordPress article IDs and five original fields are NOT
    # editable author problems. This guard runs before author-only repair:
    # a missing Merksatz must never mask a forged source identity.
    expected_rows = original_wordpress_package["k0_intake"]["items"]
    expected_ids = [row["article_id"] for row in
                    original_wordpress_package["word_press_order_receipt"]["items"]]
    def require_original_identity(value):
        articles = value.get("articles") if isinstance(value, dict) else None
        if (not isinstance(articles, list) or len(articles) != len(expected_rows)
                or any(not isinstance(row, dict) or
                       row.get("article_id") != aid or
                       row.get("original_five_fields") != source
                       for row, aid, source in zip(articles, expected_ids,
                                                   expected_rows))):
            raise AuthoringBlocked("AUTHOR_DRAFT_ORIGINAL_ARTICLE_IDENTITY_MISMATCH")
    for attempt in range(max_retries + 1):
        require_original_identity(draft)
        try:
            validated = validate_current_hab_author_draft_preflight(
                original_wordpress_package, draft, original_source_receipt,
                registry_path=registry_path)
        except AuthoringBlocked as error:
            reason = str(error)
            # Source/identity/authorisation errors belong to another owner;
            # an editorial callback may NOT replace or approve any source.
            if not reason.startswith(("HAB_EDITORIAL_", "HAB_AUTHOR_",
                                     "AUTHOR_DRAFT_", "HAB_HARD_",
                                     "HAB_ORIGINAL_HARD_SUBSET_FAILED")):
                raise
            if attempt == max_retries:
                raise AuthoringBlocked(
                    "KMULTI_AUTHOR_REPAIR_EXHAUSTED:" + reason) from error
            observed.append({"attempt":attempt + 1, "owner":"KMULTI_AUTHOR",
                             "repair_required":reason})
            replacement = repair_author(deepcopy(draft), reason, attempt + 1)
            if not isinstance(replacement, dict) or replacement == draft:
                raise AuthoringBlocked("KMULTI_AUTHOR_REPAIR_NOT_PROVIDED")
            draft = deepcopy(replacement)
        else:
            return {
                "contract":"KMULTI_HAB_AUTHOR_OWNER_REPAIR_PREFLIGHT_V1",
                "status":"AUTHOR_PREFLIGHT_PASSED_FULL_QA_NOT_APPROVED",
                "repair_attempts":len(observed),
                "repair_events":observed,
                "checked_original_article_count":validated["article_count"],
                "preflight":validated,
                "repaired_draft":draft,
                "independent_fact_approval":False,
                "full_quality_approval":False,
                "word_press_import_created":False,
                "publish_allowed":False,
            }
    raise AuthoringBlocked("KMULTI_AUTHOR_REPAIR_UNREACHABLE")
