"""Current original K-Multi Hab author station: real 3-manuscript identity and refusal tests.

No legacy K0 writer, no fake full QA. Original Languagetool is separately run
on the actual immutable manuscripts by the original existing LT68 owner.
"""
import copy
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
from kmulti_authoring_station import validate_current_hab_author_draft_preflight,AuthoringBlocked
PK=json.loads((ROOT/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json').read_text())
SRC=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/real_source_receipt_20261121.json').read_text())
DRAFT=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/hab_3_original_authored_drafts_NOT_RELEASED.json').read_text())
REG=ROOT/'offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json'

class CurrentHabDrafts(unittest.TestCase):
    def test_all_three_genuine_author_manuscripts_pass_preflight(self):
        x=validate_current_hab_author_draft_preflight(PK,DRAFT,SRC,registry_path=REG, require_editorial_style=False, enforce_hab_hard_subset=False)
        self.assertEqual(x['article_count'],3)
        self.assertEqual(len(x['items']),3)
        self.assertTrue(all(750 <= q['word_count_excluding_tables_and_h2'] <= 900 for q in x['items']))
        self.assertEqual([q['original_source_traces'] for q in x['items']],[4,4,4])
        self.assertFalse(x['writer_release_ready']);self.assertFalse(x['publish_allowed'])
        self.assertFalse(x['full_hab_quality_approved'])
        self.assertFalse(x['fact_owner_semantic_approval'])
        self.assertFalse(x['word_press_import_file_created'])
    def blocked(self,change,target='draft',code='AUTHOR_DRAFT'):
        p,d,s=copy.deepcopy(PK),copy.deepcopy(DRAFT),copy.deepcopy(SRC)
        change({'package':p,'draft':d,'source':s}[target])
        with self.assertRaises(AuthoringBlocked) as c:
            validate_current_hab_author_draft_preflight(p,d,s,registry_path=REG, require_editorial_style=False, enforce_hab_hard_subset=False)
        self.assertIn(code,str(c.exception))
    def test_invalid_link_is_decided_by_existing_owner_once(self):
        from unittest.mock import patch
        import kmulti_authoring_station as owner
        with patch.object(owner,'inspect_hab_original_hard_subset',
                          wraps=owner.inspect_hab_original_hard_subset) as check:
            self.blocked(lambda a:a['articles'][0].update(
                html=a['articles'][0]['html']+'<a href="/category/other/">test</a>'),
                code='THREE_INTERNAL_LINKS_INVALID')
            self.assertEqual(check.call_count,1)
    def test_extra_article_rejected(self):self.blocked(lambda a:a['articles'].append(copy.deepcopy(a['articles'][0])),code='COUNT_INCOMPLETE')
    def test_missing_article_rejected(self):self.blocked(lambda a:a['articles'].pop(),code='COUNT_INCOMPLETE')
    def test_changed_keyword_rejected(self):self.blocked(lambda a:a['articles'][0]['original_five_fields'].update(target_keyword='anders'),code='IDENTITY_MISMATCH')
    def test_other_article_id_rejected(self):self.blocked(lambda a:a['articles'][1].update(article_id='article:'+'a'*24),code='IDENTITY_MISMATCH')
    def test_too_short_article_rejected(self):
        a=copy.deepcopy(DRAFT)
        # Removing a 100+ word paragraph is a guaranteed word-budget violation.
        import re
        a['articles'][1]['html']=re.sub(r'<p>Bei Kameras können Aufnahmen.*?</p>','',a['articles'][1]['html'],count=1,flags=re.S)
        a['articles'][1]['html']=re.sub(r'<p>Eine Bewegungserkennung soll.*?</p>','',a['articles'][1]['html'],count=1,flags=re.S)
        with self.assertRaisesRegex(AuthoringBlocked,'WORD_RANGE_750_TO_900_NOT_MET'):
            validate_current_hab_author_draft_preflight(PK,a,SRC,registry_path=REG, require_editorial_style=False, enforce_hab_hard_subset=False)
    def test_removed_trace_rejected(self):self.blocked(lambda a:a['articles'][0].update(html=a['articles'][0]['html'].replace('ppm-source-trace','not-a-source-trace',1)),code='SOURCE_TRACE_BINDING_INVALID')
    def test_wrong_hash_in_trace_rejected(self):self.blocked(lambda a:a['articles'][0].update(html=a['articles'][0]['html'].replace('data-source-hash="','data-source-hash="'+'0'*64,1)),code='SOURCE_TRACE_BINDING_INVALID')
    def test_duplicate_internal_link_forbidden(self):self.blocked(lambda a:a['articles'][0].update(html=a['articles'][0]['html']+'<a href="/category/other/">test</a>'),code='THREE_INTERNAL_LINKS_INVALID')
    def test_no_comparison_table_forbidden(self):self.blocked(lambda a:a['articles'][1].update(html=a['articles'][1]['html'].replace('system-129-table comparison-table','not-a-table')),code='BASIC_STRUCTURE_UNSUITABLE')
    def test_forged_full_hard_pass_forbidden(self):self.blocked(lambda a:a.update(full_hab_110_hard_rules_verified=True),code='FALSE_RELEASE')
    def test_forged_real_lt_pass_forbidden(self):self.blocked(lambda a:a.update(real_languagetool_verified=True),code='FALSE_RELEASE')
    def test_forged_source_semantic_pass_forbidden(self):self.blocked(lambda a:a.update(independent_source_fact_approval_verified=True),code='FALSE_RELEASE')
    def test_wrong_source_receipt_hash_forbidden(self):self.blocked(lambda a:a.update(real_source_receipt_sha256='0'*64),code='SOURCE_RECEIPT_HASH_CHANGED')
    def test_false_research_approval_forbidden(self):self.blocked(lambda a:a.update(semantic_fact_approval=True),target='source',code='PREMATURE_APPROVAL')
    def test_changed_actual_original_source_keyword_rejected(self):
        from portal_auto.kmulti_portal_entry import EntryBlocked
        p=copy.deepcopy(PK);p['k0_intake']['items'][0]['target_keyword']='changed'
        with self.assertRaises(EntryBlocked):validate_current_hab_author_draft_preflight(p,DRAFT,SRC,registry_path=REG, require_editorial_style=False, enforce_hab_hard_subset=False)
    def test_missing_approved_type_metadata_refused(self):
        self.blocked(lambda a:a['articles'][0].pop('type_metadata'),code='TYPE_METADATA_MISSING_OR_WRONG')
    def test_missing_criteria_list_refused(self):
        self.blocked(lambda a:a['articles'][0].update(html=a['articles'][0]['html'].replace('data-kmulti-list="criteria"','data-kmulti-list="other"',1)),code='APPROVED_TYPE_LISTS_MISSING')
    def test_missing_comparison_disadvantages_refused(self):
        self.blocked(lambda a:a['articles'][1].update(html=a['articles'][1]['html'].replace('data-kmulti-list="disadvantages"','data-kmulti-list="other"',1)),code='APPROVED_TYPE_LISTS_MISSING')
    def test_wrong_original_link_role_refused(self):
        self.blocked(lambda a:a['articles'][0].update(html=a['articles'][0]['html'].replace('data-kmulti-link-role="parent_category"','data-kmulti-link-role="duplicate"',1)),code='THREE_LINK_ROLES_MISSING')
    def test_missing_further_information_refused(self):
        self.blocked(lambda a:a['articles'][1].update(html=a['articles'][1]['html'].replace('data-kmulti-block="further_information"','data-kmulti-block="other"',1)),code='TYPE_BLOCKS_MISSING')
    def test_duplicate_original_section_ids_refused(self):
        self.blocked(lambda a:a['articles'][0].update(html=a['articles'][0]['html'].replace('id="kmulti-hab-section-2"','id="kmulti-hab-section-1"',1)),code='DUPLICATE_OR_UNBOUND_SECTION_ID')
    def test_short_original_conclusion_refused(self):
        import re
        def short(a):
            original=a['articles'][0]['html']
            a['articles'][0]['html']=re.sub(r'(<section\b[^>]*data-kmulti-block="conclusion"[^>]*><h2>Fazit</h2>\s*<p>).*?(</p>)',r'\1Kurzes Fazit.\2',original,count=1,flags=re.S)
        self.blocked(short,code='TYPE_CONCLUSION_RATIO_TOO_LOW')
    def test_missing_post_table_summary_refused(self):
        import re
        def clear(a):
            original=a['articles'][1]['html']
            a['articles'][1]['html']=re.sub(r'(</table>\s*<p>).*?(</p>)',r'\1Kurz.\2',original,count=1,flags=re.S)
        self.blocked(clear,code='TABLE_SUMMARY_REQUIRED_12_TO_35')
    def test_original_article_metadata_immutable(self):
        before=copy.deepcopy(PK),copy.deepcopy(DRAFT),copy.deepcopy(SRC)
        validate_current_hab_author_draft_preflight(PK,DRAFT,SRC,registry_path=REG, require_editorial_style=False, enforce_hab_hard_subset=False)
        self.assertEqual(before,(PK,DRAFT,SRC))


# Editorial safety-style regression uses the SAME original K-Multi author-owner.
# It does not reinterpret the existing five Hab types or sign missing fact QA.
from kmulti_authoring_station import inspect_hab_editorial_style
from html import unescape
import re
STYLE_TRIAL = json.loads((
    ROOT / 'offline_writer_dev/portal_auto/hab_current/'
    'hab_3_editorial_safety_style_CANDIDATE_NOT_RELEASED.json'
).read_text(encoding='utf-8'))


class HabEditorialSafetyStyleTests(unittest.TestCase):
    def test_merksatz_mandatory_by_default_on_current_full_articles(self):
        with self.assertRaisesRegex(AuthoringBlocked, 'HAB_EDITORIAL_MERKSATZ_REQUIRED'):
            validate_current_hab_author_draft_preflight(
                PK, DRAFT, SRC, registry_path=REG)
        result = validate_current_hab_author_draft_preflight(
            PK, STYLE_TRIAL, SRC, registry_path=REG,
            enforce_hab_hard_subset=False)
        self.assertEqual(result['article_count'], 3)
        self.assertFalse(result['publish_allowed'])

    def test_three_true_original_articles_intentionally_fail_new_merksatz_gate(self):
        with self.assertRaisesRegex(AuthoringBlocked, 'HAB_EDITORIAL_MERKSATZ_REQUIRED'):
            validate_current_hab_author_draft_preflight(
                PK, DRAFT, SRC, registry_path=REG,
                require_editorial_style=True)

    def test_trial_all_three_pass_same_original_author_owner(self):
        result = validate_current_hab_author_draft_preflight(
            PK, STYLE_TRIAL, SRC, registry_path=REG,
            require_editorial_style=True,enforce_hab_hard_subset=False)
        self.assertEqual(result['article_count'], 3)
        rows = [r['editorial_safety_style_format_only'] for r in result['items']]
        self.assertEqual([r['merksatz_count'] for r in rows], [1, 1, 1])
        self.assertEqual([r['warning_count'] for r in rows], [1, 0, 0])
        self.assertTrue(all(r['status'] == 'MERKSATZ_FORMAT_PASS_NOT_FACT_RELEASE'
                            for r in rows))
        self.assertTrue(all(not r['warning_semantic_risk_and_action_approved']
                            for r in rows))
        self.assertFalse(result['fact_owner_semantic_approval'])
        self.assertFalse(result['full_hab_quality_approved'])
        self.assertFalse(result['publish_allowed'])

    def test_new_trial_does_not_change_original_five_fields_or_facts(self):
        self.assertEqual(STYLE_TRIAL['source_batch_sha256'],
                         DRAFT['source_batch_sha256'])
        self.assertEqual(len(STYLE_TRIAL['articles']), 3)
        for o, n in zip(DRAFT['articles'], STYLE_TRIAL['articles']):
            for key in o.keys():
                if key != 'html':
                    self.assertEqual(o[key], n[key], key)
            old_sources = re.findall(r'<span[^>]*class="ppm-source-trace"[^>]*>',
                                     o['html'])
            new_sources = re.findall(r'<span[^>]*class="ppm-source-trace"[^>]*>',
                                     n['html'])
            self.assertEqual(old_sources, new_sources)
            self.assertEqual(re.findall(r'<a\b[^>]*>', o['html']),
                             re.findall(r'<a\b[^>]*>', n['html']))
            self.assertEqual(re.findall(r'<h2[^>]*>.*?</h2>', o['html']),
                             re.findall(r'<h2[^>]*>.*?</h2>', n['html']))

            def visible_words(x):
                return sorted(re.sub(r'<[^>]+>', ' ', unescape(x))
                              .split())
            original_html = o['html']
            if o['original_five_fields']['title'].startswith('Abholbox mit Code'):
                # Exactly the five pre-reviewed redundant sentences were
                # removed to meet the genuine 900-word HARD ceiling.
                removed = [
                    'Notiere die typischen Sendungen, die Abholzeiten und die Personen, die Waren einlegen oder entnehmen dürfen.',
                    'Diese technische Grenze muss schon bei der Auswahl deutlich werden.',
                    'Pauschale Sicherheitsversprechen ohne nachvollziehbare Prüfung reichen nicht.',
                    'Für größere Teams hilft eine nachvollziehbare Rechtevergabe.',
                    'Entscheide daher zuerst anhand der tatsächlichen Nutzung, nicht anhand einer möglichst langen Funktionsliste.',
                ]
                self.assertEqual(
                    STYLE_TRIAL['editorial_safety_style_trial']
                    ['article_word_length_repair']['abholbox_removed_exact_sentences'],removed)
                for sentence in removed:
                    self.assertEqual(original_html.count(sentence),1)
                    original_html=original_html.replace(sentence,'')
            original_words = visible_words(original_html)
            candidate_words = visible_words(n['html'])
            # Only two heading LABELS ("Merksatz", and maybe "Wichtig") differ;
            # all original user-visible content words remain letter-identical.
            candidate_words.remove('Merksatz')
            if 'data-kmulti-editorial="achtung"' in n['html']:
                candidate_words.remove('Wichtig')
            self.assertEqual(original_words, candidate_words)

    def test_duplicate_merksatz_is_rejected(self):
        h = STYLE_TRIAL['articles'][0]['html']
        merk = re.search(r'<aside\b[^>]*data-kmulti-editorial="merksatz"[^>]*>.*?</aside>',
                         h, re.S).group()
        with self.assertRaisesRegex(AuthoringBlocked, 'DUPLICATE_MERKSATZ'):
            inspect_hab_editorial_style(h.replace('</article>', merk + '</article>'),
                                        require_merksatz=True)

    def test_duplicate_warning_is_rejected(self):
        h = STYLE_TRIAL['articles'][0]['html']
        w = re.search(r'<aside\b[^>]*data-kmulti-editorial="achtung"[^>]*>.*?</aside>',
                      h, re.S).group()
        with self.assertRaisesRegex(AuthoringBlocked, 'DUPLICATE_WARNING'):
            inspect_hab_editorial_style(h.replace('</article>', w + '</article>'),
                                        require_merksatz=True)

    def test_missing_merksatz_blocked(self):
        h = STYLE_TRIAL['articles'][1]['html']
        h = re.sub(r'<aside\b[^>]*data-kmulti-editorial="merksatz"[^>]*>.*?</aside>',
                   '', h, count=1, flags=re.S)
        with self.assertRaisesRegex(AuthoringBlocked, 'MERKSATZ_REQUIRED'):
            inspect_hab_editorial_style(h, require_merksatz=True)

    def test_unlabelled_box_rejected(self):
        h = STYLE_TRIAL['articles'][1]['html'].replace(
            '<strong>Merksatz</strong>', '<strong>Verschiedenes</strong>', 1)
        with self.assertRaisesRegex(AuthoringBlocked, 'CONTENT_INVALID'):
            inspect_hab_editorial_style(h, require_merksatz=True)

    def test_short_warntext_rejected(self):
        h = STYLE_TRIAL['articles'][0]['html']
        h = re.sub(r'(<aside\b[^>]*data-kmulti-editorial="achtung"[^>]*>'
                   r'<strong>Wichtig</strong><p>).*?(</p></aside>)',
                   r'\1Gefahr beachten.\2', h, count=1, flags=re.S)
        with self.assertRaisesRegex(AuthoringBlocked, 'LENGTH_INVALID'):
            inspect_hab_editorial_style(h, require_merksatz=True)

    def test_duplicate_text_rejected(self):
        h = STYLE_TRIAL['articles'][2]['html']
        statement = re.search(r'<aside\b[^>]*data-kmulti-editorial="merksatz"'
                              r'[^>]*><strong>Merksatz</strong><p>(.*?)</p></aside>',
                              h, re.S).group(1)
        h = h.replace('<p data-kmulti-block="intro">',
                      '<p data-kmulti-block="intro">' + statement + ' ', 1)
        with self.assertRaisesRegex(AuthoringBlocked, 'DUPLICATE_TEXT'):
            inspect_hab_editorial_style(h, require_merksatz=True)

    def test_merksatz_after_conclusion_rejected(self):
        h = STYLE_TRIAL['articles'][0]['html']
        marker = re.search(r'<aside\b[^>]*data-kmulti-editorial="merksatz"[^>]*>'
                           r'.*?</aside>', h, re.S).group()
        h = h.replace(marker, '').replace('</article>', marker + '</article>')
        with self.assertRaisesRegex(AuthoringBlocked, 'POSITION_INVALID'):
            inspect_hab_editorial_style(h, require_merksatz=True)

    def test_never_claims_real_hab_110_or_wordpress_release(self):
        self.assertFalse(STYLE_TRIAL['publish_allowed'])
        self.assertFalse(STYLE_TRIAL['full_hab_110_hard_rules_verified'])
        self.assertFalse(STYLE_TRIAL['independent_source_fact_approval_verified'])
        self.assertFalse(STYLE_TRIAL['real_languagetool_verified'])
        self.assertFalse(STYLE_TRIAL['editorial_safety_style_trial']
                         ['wordpress_import_allowed'])



class HabOriginalHardSubsetTests(unittest.TestCase):
    """Actual existing Hab author-owner evaluation; all unexecuted IDs stay NOT_EXECUTED."""

    def run_trial(self, changed=None):
        data=copy.deepcopy(STYLE_TRIAL)
        if changed:
            changed(data)
        # Diagnostic only: the production author still blocks all HARD failures.
        return validate_current_hab_author_draft_preflight(
            PK,data,SRC,registry_path=REG,enforce_hab_hard_subset=False)

    def test_original_catalog_all_real_receipts_not_hardcoded_to_56(self):
        report=self.run_trial()
        self.assertEqual(report['article_count'],3)
        for a in report['items']:
            x=a['original_hab_110_partial']
            self.assertEqual(x['original_hard_rule_catalog_total'],110)
            self.assertGreaterEqual(x['actually_executed'],70)  # category semantics now genuinely open
            self.assertEqual(x['actually_executed'],x['passed']+x['failed'])
            self.assertEqual(x['actually_executed']+x['not_executed'],110)
            self.assertGreater(x['failed'],0)
            self.assertLessEqual(x['not_executed'],40)
            self.assertEqual(len(x['rules']),110)
            self.assertEqual(len({r['id'] for r in x['rules']}),110)
            self.assertFalse(x['full_110_hard_rules_verified'])
            self.assertFalse(x['publish_allowed'])
        self.assertFalse(report['full_hab_quality_approved'])
        self.assertFalse(report['word_press_import_file_created'])

    def test_original_source_owner_excerpt_proofs_bound_without_claiming_semantics(self):
        report=self.run_trial()
        self.assertEqual(report['article_count'],3)
        for row in report['items']:
            ledger=row['original_hab_110_partial']
            matched=[r for r in ledger['rules']
                     if r['id']=='facts.referenced_fact_verified']
            self.assertEqual(len(matched),1)
            self.assertEqual(matched[0]['status'],'PASS')
            self.assertTrue(matched[0]['evidence']['original_source_receipt_verified'])
            self.assertFalse(matched[0]['evidence']['full_article_semantic_approval_claimed'])
            self.assertFalse(ledger['full_110_hard_rules_verified'])
        self.assertFalse(report['fact_owner_semantic_approval'])

    def blocked(self,change,rule_id):
        report=self.run_trial(change)
        rejected={row['id'] for item in report['items']
                  for row in item['original_hab_110_partial']['rules']
                  if row['status']=='FAIL'}
        self.assertIn(rule_id,rejected,
                      'Original QA owner did not reject the deliberate mutation')
        self.assertFalse(report['full_hab_quality_approved'])

    def test_three_item_criteria_list_is_rejected(self):
        def change(d):
            h=d['articles'][0]['html']
            h=h.replace('<li>Prüfe die Vertragsbedingungen zu Updates, Ersatzteilen und laufenden Gebühren.</li>','',1)
            d['articles'][0]['html']=h
        self.blocked(change,'structure.list_minimum_items')

    def test_one_paragraph_fazit_rejected(self):
        def change(d):
            h=d['articles'][0]['html']
            begin=h.index('data-kmulti-block="conclusion"')
            first=h.index('</p>\n<p>',begin)
            h=h[:first]+h[first:].replace('</p>\n<p>',' ',1)
            d['articles'][0]['html']=h
        self.blocked(change,'conclusion.minimum_paragraphs')

    def test_too_few_paragraphs_rejected(self):
        def change(d):
            h=d['articles'][0]['html']
            h=h.replace('</p>\n<p>',' ',2)
            d['articles'][0]['html']=h
        self.blocked(change,'structure.paragraph_floor')

    def test_duplicate_sentence_from_new_catalog_rules_fails(self):
        def change(d):
            h=d['articles'][2]['html']
            sentence='Eine Kamera allein verhindert keinen Zutritt.'
            self.assertEqual(h.count(sentence),1)
            d['articles'][2]['html']=h.replace(sentence,sentence+' '+sentence,1)
        self.blocked(change,'surface.repetition_forbidden')

    def test_three_same_heading_start_words_rejected(self):
        def change(d):
            h=d['articles'][2]['html']
            h=h.replace('<h2>Cloud, lokale Speicherung und Fernzugriff</h2>',
                        '<h2>Welche Cloud, lokale Speicherung und Fernzugriff?</h2>',1)
            h=h.replace('<h2>Sicherheitsupdates und Netzwerk einbeziehen</h2>',
                        '<h2>Welche Sicherheitsupdates und Netzwerke?</h2>',1)
            d['articles'][2]['html']=h
        self.blocked(change,'heading.phrase_family_repetition_forbidden')

    def test_forbidden_generator_phrase_rejected(self):
        def change(d):
            h=d['articles'][2]['html']
            d['articles'][2]['html']=h.replace(
                '<p data-kmulti-block="intro">',
                '<p data-kmulti-block="intro">Beim Thema „Sicherheit“ ',1)
        self.blocked(change,'surface.non_template_language')

    def test_long_h2_rejected(self):
        def change(d):
            h=d['articles'][0]['html']
            h=h.replace('<h2>Welche Aufgabe soll die Abholbox erfüllen?</h2>',
                        '<h2>Welche Aufgabe soll die Abholbox im individuellen betrieblichen Auslieferungsprozess mit zeitversetzter Übergabe genau erfüllen?</h2>',1)
            d['articles'][0]['html']=h
        self.blocked(change,'heading.hard_length')


class CompleteExistingHabWpCategoryEvidence(unittest.TestCase):
    """Regression for original complete WordPress taxonomies, no new K-Multi station."""
    batch='b3db5169b0dfa16132374e75264e514b6f5e5890762219106797884a13d16a05'

    @classmethod
    def setUpClass(cls):
        cls.wp=json.loads((ROOT/'kmulti_inbox/20261127-hab-5-versicherungen-user-original-wordpress.json').read_text())
        cls.source=json.loads((ROOT/'kmulti_research_receipts'/(cls.batch+'.json')).read_text())
        cls.draft=json.loads((ROOT/'kmulti_author_drafts'/(cls.batch+'.json')).read_text())
        cls.snapshot=json.loads((ROOT/'offline_rules/portal_bindings/hab_und_bewahr/HAB_FROZEN_WP_CATEGORY_READBACK.json').read_text())

    def run_author_owner(self):
        return validate_current_hab_author_draft_preflight(
            self.wp,self.draft,self.source,registry_path=REG)

    def test_original_five_articles_and_all_category_links_pass_same_owner(self):
        # Preserve the real historical articles; the weak comparison row is
        # deliberately reported by the original owner, not repaired in a test.
        r=validate_current_hab_author_draft_preflight(
            self.wp,self.draft,self.source,registry_path=REG,enforce_hab_hard_subset=False)
        self.assertEqual(r['article_count'],5)
        self.assertEqual(self.snapshot['source_category_count'],len(self.snapshot['categories']))
        terms={c['slug']:c for c in self.snapshot['categories']}
        self.assertEqual(len(terms),2199)
        self.assertTrue(all(x['category'] in terms for x in self.wp['k0_intake']['items']))
        for i,item in enumerate(r['items']):
            failures=[x['id'] for x in item['original_hab_110_partial']['rules'] if x['status']=='FAIL']
            self.assertEqual(failures,['table.value_required_if_present'] if i==0 else [])
        self.assertFalse(r['word_press_import_file_created'])
        self.assertFalse(r['full_hab_quality_approved'])
        self.assertFalse(r['language_tool_performed'])

    def test_incomplete_or_tampered_readback_still_refused(self):
        from unittest.mock import patch
        import hashlib
        original_read=Path.read_text
        def with_modified_snapshot(change):
            bad=copy.deepcopy(self.snapshot)
            change(bad)
            def intercept(path,*args,**kwargs):
                if path.name=='HAB_FROZEN_WP_CATEGORY_READBACK.json':
                    return json.dumps(bad,ensure_ascii=False)
                return original_read(path,*args,**kwargs)
            with patch.object(Path,'read_text',intercept):
                with self.assertRaisesRegex(AuthoringBlocked,
                        'HAB_FROZEN_WORDPRESS_CATEGORY_SOURCE_RECEIPT_INVALID'):
                    self.run_author_owner()
        with_modified_snapshot(lambda d:d['categories'].pop())
        with_modified_snapshot(lambda d:d['categories'][0].update(term_id=d['categories'][1]['term_id']))
        with_modified_snapshot(lambda d:d['categories'][0].update(name='Manipulierter Kategoriename'))
        with_modified_snapshot(lambda d:d.update(source_snapshot_complete=False))
        with_modified_snapshot(lambda d:d.update(category_tree_complete=False))

    def test_wrong_real_category_and_link_never_become_valid(self):
        from kmulti_authoring_station import inspect_hab_original_hard_subset
        from portal_auto.kmulti_portal_entry import load_registry,verify_source
        jobs=json.loads((ROOT/'kmulti_author_jobs'/(self.batch+'.json')).read_text())
        bad=copy.deepcopy(self.snapshot)
        for c in bad['categories']:
            if c['slug']=='vs-motorradversicherung-tarife-vergleichen':
                c['name']='Falsche Kategorie'
        art=self.draft['articles'][2]
        actual=inspect_hab_original_hard_subset(art,self.source['items'][2],
            rulebook=jobs['jobs'][2]['rulebook'],
            required_blocks={'intro','conclusion','further_information','table','options','comparison'},
            required_lists={'advantages','disadvantages'},wp_category_readback=bad)
        checks={x['id']:x['status'] for x in actual['rules']}
        self.assertEqual(checks['links.bound_pairs_exact'],'FAIL')
        self.assertEqual(checks['wordpress.semantic_category_binding'],'NOT_EXECUTED')
        self.assertFalse(actual['full_110_hard_rules_verified'])


if __name__=='__main__':unittest.main()
