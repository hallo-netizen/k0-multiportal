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
        x=validate_current_hab_author_draft_preflight(PK,DRAFT,SRC,registry_path=REG)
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
            validate_current_hab_author_draft_preflight(p,d,s,registry_path=REG)
        self.assertIn(code,str(c.exception))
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
            validate_current_hab_author_draft_preflight(PK,a,SRC,registry_path=REG)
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
        with self.assertRaises(EntryBlocked):validate_current_hab_author_draft_preflight(p,DRAFT,SRC,registry_path=REG)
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
        validate_current_hab_author_draft_preflight(PK,DRAFT,SRC,registry_path=REG)
        self.assertEqual(before,(PK,DRAFT,SRC))

if __name__=='__main__':unittest.main()
