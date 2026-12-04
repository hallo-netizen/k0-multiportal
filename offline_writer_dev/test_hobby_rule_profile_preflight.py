"""Regression of the ONE real Hobby source-to-quality candidate compilation.

The code does NOT execute 121 checks and MUST fail closed until 114 HARD owners
have truly executed. Testing never produces release, signature, K0 or WP file.
"""
import copy
import json
import unittest
from pathlib import Path
from hobby_rule_profile_preflight import (
    compile_candidate, three_original_faq_preflight, produce, ProfileBlocked,
    REGISTRY, CATALOG, RULE_DIR, COMMON, TYPE_IDS, TYPES,
)

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

class OriginalHobbyRulesIntoOneCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = compile_candidate()
        cls.preview = three_original_faq_preflight(cls.profile)
        cls.registry = load(REGISTRY)
        cls.catalog = load(CATALOG)
        cls.books = {p.name:load(p) for p in (RULE_DIR / COMMON, *(
            RULE_DIR / (i+".json") for i in TYPE_IDS))}

    def test_01_five_exact_original_types(self):
        self.assertEqual([x["original_wordpress_type"] for x in self.profile["profiles"]],list(TYPES))

    def test_02_five_independent_own_id_bindings(self):
        self.assertEqual([x["original_kmulti_rulebook_id"] for x in self.profile["profiles"]],list(TYPE_IDS))

    def test_03_shared_catalog_only_once(self):
        self.assertEqual(self.profile["shared_catalog_file"],"offline_rules/shared/RULE_CATALOG.json")
        self.assertEqual(len(self.profile["original_121_rule_ids"]),121)

    def test_04_114_hard_not_claimed_as_passed(self):
        self.assertEqual(len(self.profile["hard_rule_ids_NOT_RUN"]),114)
        self.assertEqual(self.profile["hard_qa_passes_claimed"],0)

    def test_05_seven_targets_are_not_hard_gates(self):
        self.assertEqual(len(self.profile["guidance_rule_ids_NOT_A_HARD_PASS"]),7)

    def test_06_original_121_ids_unique(self):
        self.assertEqual(len(set(self.profile["original_121_rule_ids"])),121)

    def test_07_every_original_rule_has_one_original_owner(self):
        self.assertEqual(set(self.profile["original_121_rule_owners"]),set(self.profile["original_121_rule_ids"]))
        self.assertTrue(all(self.profile["original_121_rule_owners"].values()))

    def test_08_all_three_original_scopes_accounted_once(self):
        groups=self.profile["rule_scopes"]
        self.assertEqual({k:len(v) for k,v in groups.items()},
                         {"ARTICLE":92,"PACKAGE_INTEGRITY":21,"SYSTEM":8})
        self.assertEqual(len(set(sum(groups.values(),[]))),121)

    def test_09_shared_hobby_rules_not_copied_five_times(self):
        self.assertEqual(self.profile["shared_rule_count_once"],12)
        self.assertEqual(len({p["shared_rulebook_file"] for p in self.profile["profiles"]}),1)

    def test_10_own_hobby_rule_count_unique(self):
        self.assertEqual([len(p["own_type_rule_ids"]) for p in self.profile["profiles"]],
                         [6,5,6,7,7])
        self.assertEqual(self.profile["type_specific_rule_count_total"],31)
        self.assertEqual(len(set(sum([p["own_type_rule_ids"] for p in self.profile["profiles"]],[]))),31)

    def test_11_all_five_inherit_one_unchanged_general_text_source(self):
        self.assertEqual(self.profile["general_text_values_source"],
                         "offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json")
        self.assertEqual(self.profile["general_text_values_git_blob_sha"],
                         "ed5e058ffd76571b94c739dd1d85b482d24e4a65")
        self.assertEqual(len({p["general_text_rule_reference"]["general_text_rule_inheritance"]
                              for p in self.profile["profiles"]}),1)

    def test_12_original_common_words_h2_paragraphs_unchanged(self):
        v=self.profile["unmodified_general_text_rule_values"]
        self.assertEqual((v["balance"]["hard_total_words_min"],
                          v["balance"]["hard_total_words_max"]),(750,900))
        self.assertEqual(v["ppm_parity"]["content"]["minimum_h2"],4)
        self.assertEqual(v["ppm_parity"]["content"]["minimum_paragraphs"],16)

    def test_13_no_per_portal_formal_value_overrides(self):
        for book in self.profile["profiles"]:
            self.assertEqual(set(book["general_text_rule_reference"]),
                             {"values_are","general_text_rule_inheritance",
                              "no_hobby_word_heading_link_list_table_or_conclusion_override"})
            self.assertTrue(book["general_text_rule_reference"][
                             "no_hobby_word_heading_link_list_table_or_conclusion_override"])

    def test_14_original_common_internal_links_unchanged(self):
        self.assertEqual(self.profile["unmodified_general_text_rule_values"][
                         "global"]["visible_links_exact"],3)

    def test_15_original_common_conditional_table_rule_unchanged(self):
        self.assertEqual(self.profile["unmodified_general_text_rule_values"][
                         "table"]["presence_policy"]["FAQ"],"REQUIRED_UNLESS_EXCEPTION")

    def test_16_real_three_faq_metadata_match(self):
        self.assertEqual(self.preview["sample_count"],3)
        self.assertTrue(all(p["original_type"]=="FAQ" for p in self.preview["rows"]))

    def test_17_current_three_FAQ_one_author_repair_original_general_values(self):
        self.assertTrue(all(not p["own_editorial_targets_match"] for p in self.preview["rows"]))
        self.assertTrue(all(p["general_text_rules_author_repair_required"] for p in self.preview["rows"]))
        self.assertTrue(self.preview["one_original_author_repair_required"])

    def test_18_existing_source_review_is_not_re_signed(self):
        self.assertEqual(self.preview["source_list_unique_urls"],10)
        self.assertEqual(self.preview["earlier_evidenced_source_quotes"],16)
        self.assertFalse(self.preview["research_complete"])

    def test_19_no_quality_release_flag(self):
        for k in ("approved_hobby_values","real_facts_owner_approved",
                  "full_121_owner_QA_executed","trusted_QA_signer_approved",
                  "writer_allowed","publish_allowed","wordpress_import_created"):
            self.assertFalse(self.profile[k])

    def test_20_tampered_fifth_type_binding_blocks(self):
        x=copy.deepcopy(self.registry)
        h=next(p for p in x["portals"] if p["id"]=="hobby_depot")
        h["article_type_bindings"]["Anleitung"]="HOBBY_PFLEGE"
        with self.assertRaisesRegex(ProfileBlocked,"FIVE_ORIGINAL_MINI_TYPES_ONE_TO_ONE_REQUIRED"):
            compile_candidate(registry=x)

    def test_21_unknown_additional_type_blocks(self):
        x=copy.deepcopy(self.registry)
        h=next(p for p in x["portals"] if p["id"]=="hobby_depot")
        h["article_type_bindings"]["Porträt & Bericht"]="HOBBY_PORTRAET"
        with self.assertRaisesRegex(ProfileBlocked,"FIVE_ORIGINAL_MINI_TYPES_ONE_TO_ONE_REQUIRED"):
            compile_candidate(registry=x)

    def test_22_missing_one_121_rule_blocks(self):
        x=copy.deepcopy(self.catalog)
        x["rules"].pop()
        with self.assertRaisesRegex(ProfileBlocked,"121_CATALOG_INCOMPLETE"):
            compile_candidate(catalog=x)

    def test_23_duplicate_one_rule_id_blocks(self):
        x=copy.deepcopy(self.catalog)
        x["rules"][0]["id"]=x["rules"][1]["id"]
        with self.assertRaisesRegex(ProfileBlocked,"CATALOG_RULE_ID_DUPLICATE_OR_MISSING"):
            compile_candidate(catalog=x)

    def test_24_unapproved_shared_book_cannot_be_forged_to_approved(self):
        x=copy.deepcopy(self.books)
        x[COMMON]["status"]="KMULTI_HOBBY_SHARED_RULES_APPROVED_AND_VERIFIED"
        with self.assertRaisesRegex(ProfileBlocked,"UNAUTHORIZED_SHARED_BOOK_STATE"):
            compile_candidate(books=x)

    def test_25_unapproved_type_book_cannot_be_forged_to_approved(self):
        x=copy.deepcopy(self.books)
        x["HOBBY_FAQ.json"]["status"]="KMULTI_HOBBY_RULEBOOK_APPROVED_AND_VERIFIED"
        with self.assertRaisesRegex(ProfileBlocked,"UNAUTHORIZED_TYPE_BOOK_STATE"):
            compile_candidate(books=x)

    def test_26_second_copy_of_shared_rules_blocks(self):
        x=copy.deepcopy(self.books)
        x["HOBBY_FAQ.json"]["shared_hobby_policy_ref"]="HOBBY_FAQ_DUPLICATE_COMMON.json"
        with self.assertRaisesRegex(ProfileBlocked,"SHARED_RULES_NOT_SINGLE_REFERENCE"):
            compile_candidate(books=x)

    def test_27_nonaligned_type_book_blocks(self):
        x=copy.deepcopy(self.books)
        x["HOBBY_PFLEGE.json"]["wordpress_article_type"]="Anleitung"
        with self.assertRaisesRegex(ProfileBlocked,"ORIGINAL_HOBBY_TYPE_OR_ID_CHANGED"):
            compile_candidate(books=x)

    def test_28_hard_value_injected_into_editorial_target_blocks(self):
        x=copy.deepcopy(self.books)
        x["HOBBY_FAQ.json"]["format_guidance"]["values_are"]="APPROVED_HARD_LIMITS"
        with self.assertRaisesRegex(ProfileBlocked,"HOBBY_FORMAL_OVERRIDE_FORBIDDEN"):
            compile_candidate(books=x)

    def test_29_source_owner_review_cannot_falsely_self_approve(self):
        from hobby_rule_profile_preflight import REVIEW
        x=load(REVIEW)
        x["research_complete"]=True
        with self.assertRaisesRegex(ProfileBlocked,"ORIGINAL_RESEARCH_APPROVAL_STATUS_MUST_NOT_BE_FORGED"):
            three_original_faq_preflight(self.profile,review=x)

    def test_30_real_article_text_identity_tamper_blocks(self):
        from hobby_rule_profile_preflight import DRAFT
        x=load(DRAFT)
        x["articles"][0]["original_five_fields"]["article_type"]="Anleitung"
        with self.assertRaisesRegex(ProfileBlocked,"FAQ_ORIGINAL_ARTICLE_IDENTITY_CHANGED"):
            three_original_faq_preflight(self.profile,draft=x)

    def test_31_missing_specific_source_citation_blocks(self):
        from hobby_rule_profile_preflight import REVIEW
        x=load(REVIEW)
        x["articles"][0]["paragraphs"][0]["source_url"]="https://fake.invalid/"
        with self.assertRaisesRegex(ProfileBlocked,"EXISTING_FACT_REVIEW_SOURCE_PROOF_MISMATCH"):
            three_original_faq_preflight(self.profile,review=x)

    def test_32_canonical_preflight_does_not_create_import_file(self):
        actual=produce()
        self.assertFalse(actual["wordpress_import_created"])
        self.assertFalse(actual["original_three_FAQ_preflight"]["wordpress_release_allowed"])
        self.assertEqual(len(actual["hard_rule_ids_NOT_RUN"]),114)


    def test_33_original_real_language_tool_exact_all_3_html_hashes(self):
        lt = self.preview["previous_actual_LT68_owner_evidence"]
        self.assertTrue(lt["verified_unchanged_byte_copy"])
        self.assertEqual(lt["file_sha256"],
                         "9aa0241a3c7b7627c77460342c4ea6d878e32b2b50ca22b3d0b238f6ebbb78c9")
        self.assertEqual(lt["article_count"], 3)
        self.assertTrue(lt["zero_open_findings"])
        self.assertTrue(all(x["actual_language_owner_status"] == "PASS_ON_CURRENT_EXACT_HTML"
                            for x in self.preview["rows"]))
        self.assertFalse(self.profile["full_121_owner_QA_executed"])

    def test_34_language_owner_report_not_current_html_must_block(self):
        from hobby_rule_profile_preflight import DRAFT
        altered = load(DRAFT)
        altered["articles"][0]["html"] = altered["articles"][0]["html"].replace("Bogenschießen", "Bogenschiessen", 1)
        with self.assertRaisesRegex(ProfileBlocked,"REAL_LT68_ARTICLE_HTML_HASH_MISMATCH"):
            three_original_faq_preflight(self.profile,draft=altered)

    def test_35_fake_language_owner_pass_is_rejected(self):
        from hobby_rule_profile_preflight import LT_EVIDENCE
        altered = load(LT_EVIDENCE)
        altered["items"][1]["unresolved_findings"] = 1
        with self.assertRaisesRegex(ProfileBlocked,"REAL_LANGUAGE_PER_ARTICLE_PROOF_INVALID"):
            three_original_faq_preflight(self.profile,language_report=altered)

    def test_36_language_owner_different_tool_cannot_claim_pass(self):
        from hobby_rule_profile_preflight import LT_EVIDENCE
        altered = load(LT_EVIDENCE)
        altered["engine"] = "FakeLanguageTool"
        with self.assertRaisesRegex(ProfileBlocked,"REAL_LANGUAGE_OWNER_EVIDENCE_INVALID"):
            three_original_faq_preflight(self.profile,language_report=altered)


    def test_37_original_word_floor_is_inherited_not_weakened(self):
        self.assertTrue(all(
            row["inherited_general_rule_deviations_REPAIR_OWNER_ONLY"]["words.hard_total_range"]
            for row in self.preview["rows"]))
        self.assertTrue(self.preview["general_text_rules_inherited_unchanged"])

    def test_38_original_h2_and_paragraph_floors_inherited(self):
        for field in ("structure.h2_floor","structure.paragraph_floor"):
            self.assertTrue(all(
                row["inherited_general_rule_deviations_REPAIR_OWNER_ONLY"][field]
                for row in self.preview["rows"]))

    def test_39_original_link_count_inherited_hobby_block_type_stays_own(self):
        self.assertTrue(all(
            row["inherited_general_rule_deviations_REPAIR_OWNER_ONLY"]["links.visible_exact"]
            for row in self.preview["rows"]))
        for row in self.preview["rows"]:
            typed=row["inherited_general_rule_deviations_REPAIR_OWNER_ONLY"]["structure.required_blocks"]
            self.assertEqual(typed["type_owner"],"HOBBY_FAQ")
            self.assertTrue(typed["not_a_proven_original_general_rule_failure"])

    def test_40_original_fact_trace_inherited_not_fake_QA(self):
        self.assertTrue(all(row[
            "inherited_general_rule_deviations_REPAIR_OWNER_ONLY"
        ]["facts.trace_required"] for row in self.preview["rows"]))
        self.assertFalse(self.profile["real_facts_owner_approved"])

    def test_41_original_table_exception_not_automatically_failed(self):
        for row in self.preview["rows"]:
            v=row["inherited_general_rule_deviations_REPAIR_OWNER_ONLY"]["table.presence_policy"]
            self.assertEqual(v["original_policy"],"REQUIRED_UNLESS_EXCEPTION")
            self.assertTrue(v["not_a_proven_individual_article_failure"])

    def test_42_five_common_gaps_are_one_grouped_author_repair(self):
        self.assertTrue(self.preview["general_formal_deviations_not_individual_error_fixes"])
        self.assertTrue(self.preview["one_original_author_repair_required"])
        self.assertFalse(self.profile["approved_hobby_values"])
        self.assertEqual(self.profile["hard_qa_passes_claimed"],0)

    def test_43_all_121_original_owner_ids_audited_exactly_once(self):
        from hobby_rule_profile_preflight import qa_rule_owner_readiness
        profile=produce()
        qa=qa_rule_owner_readiness(profile)
        self.assertEqual(len(qa["rule_rows"]),121)
        self.assertEqual(len({r["rule_id"] for r in qa["rule_rows"]}),121)
        self.assertEqual([r["rule_id"] for r in qa["rule_rows"]],
                         profile["original_121_rule_ids"])

    def test_44_hard_rules_are_not_claimed_as_real_quality_PASSES(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        self.assertEqual(audit["hard_rules"],114)
        self.assertFalse(audit["actual_complete_Hobby_121_rule_QA_executed"])
        self.assertFalse(audit["actual_114_hard_rule_owner_receipts_all_signed_and_PASSED"])
        self.assertFalse(audit["writer_allowed"])
        self.assertFalse(audit["wordpress_import_file_created"])
        self.assertTrue(all(not r["original_hobby_actual_121_qa_pass"]
                            for r in audit["rule_rows"]))

    def test_45_five_original_general_requirements_one_author_repair(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        rows=[r for r in audit["rule_rows"] if
              r["status"]=="AUTHOR_REPAIR_REQUIRED_UNCHANGED_GENERAL_RULE_VALUES"]
        self.assertEqual(len(rows),5)
        self.assertEqual({r["rule_id"] for r in rows},
                         set(audit["inherited_general_formal_deviation_rule_ids"]))
        self.assertTrue(audit["single_batch_author_repair_required"])
        self.assertTrue(all(r["classification"]=="HARD" for r in rows))

    def test_46_language_tool_owner_receipt_is_not_full_QA(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        row=next(r for r in audit["rule_rows"]
                 if r["rule_id"]=="lt68.language_zero_unresolved")
        self.assertEqual(row["status"],
                         "CURRENT_REAL_LANGUAGE_EVIDENCE_ONLY_NOT_FINAL_QA")
        self.assertFalse(row["original_hobby_actual_121_qa_pass"])
        self.assertTrue(audit["actual_LanguageTool_is_not_signed_full_QA"])

    def test_47_kmulti_readiness_does_not_read_or_import_legacy_code(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        self.assertEqual(audit["legacy_K0_Python_files_read_only"],0)
        self.assertEqual(audit["legacy_exact_id_literals_found_in_original_K0_reference"],0)
        self.assertEqual(audit["legacy_exact_id_literals_NOT_found_in_original_K0_reference"],121)
        self.assertTrue(all(r["legacy_reference_is_executable_Hobby_QA"] is False
                            for r in audit["rule_rows"]))

    def test_48_every_original_owner_scope_and_stage_preserved(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        rows=audit["rule_rows"]
        catalog=self.catalog["rules"]
        self.assertEqual(
            [(r["rule_id"],r["one_original_owner"],r["scope"],r["stage"])
             for r in rows],
            [(r["id"],r["owner"],r["scope"],r["check_stage"])
             for r in catalog])

    def test_49_no_dangling_owner_if_original_catalog_was_corrupted(self):
        from hobby_rule_profile_preflight import qa_rule_owner_readiness, ProfileBlocked
        broken=copy.deepcopy(self.profile)
        broken["original_121_rule_ids"][0]="forged.missing"
        broken["original_three_FAQ_preflight"]=self.preview
        with self.assertRaisesRegex(ProfileBlocked,"SINGLE_ORIGINAL_CATALOG_IDENTITY_CHANGED"):
            qa_rule_owner_readiness(broken)

    def test_50_still_no_end_to_end_facts_authoring_or_trusted_signer(self):
        data=produce()
        self.assertFalse(data["real_facts_owner_approved"])
        self.assertFalse(data["trusted_QA_signer_approved"])
        self.assertFalse(data["full_121_owner_QA_executed"])
        self.assertFalse(data["actual_121_owner_readiness_audit"]["publish_allowed"])


    def test_51_current_real_github_source_audit_byteexact_and_reused(self):
        import hashlib
        from hobby_rule_profile_preflight import SOURCE_AUDIT, SOURCE_AUDIT_BYTES_SHA256
        self.assertEqual(hashlib.sha256(SOURCE_AUDIT.read_bytes()).hexdigest(),
                         SOURCE_AUDIT_BYTES_SHA256)
        r=self.preview["actual_original_source_owner_receipt"]
        self.assertEqual(r["source_count"],10)
        self.assertEqual(r["reviewed_paragraphs"],30)
        self.assertEqual(r["reviewed_source_quote_count"],16)
        self.assertFalse(r["source_semantics_approved"])
        self.assertFalse(self.preview["research_complete"])

    def test_52_all_30_quotes_are_in_the_same_actual_paragraph(self):
        self.assertTrue(all(row[
            "all_reviewed_paragraph_quotes_match_exact_current_html"]
            for row in self.preview["rows"]))

    def test_53_per_source_excerpt_counts_match_original_github_audit(self):
        self.assertTrue(self.preview[
            "actual_original_source_owner_receipt"
        ]["all_original_source_excerpt_counts_match"])
        self.assertEqual(self.preview["source_list_unique_urls"],10)

    def test_54_forged_article_quote_is_blocked_without_research_redo(self):
        from hobby_rule_profile_preflight import REVIEW
        review=load(REVIEW)
        review["articles"][0]["paragraphs"][0]["article_quote"]="not present in paragraph"
        with self.assertRaisesRegex(ProfileBlocked,"EXISTING_FACT_REVIEW_QUOTE_CHANGED_IN_ARTICLE"):
            three_original_faq_preflight(self.profile,review=review)

    def test_55_shifted_review_paragraph_is_blocked(self):
        from hobby_rule_profile_preflight import REVIEW
        review=load(REVIEW)
        review["articles"][1]["paragraphs"][0]["paragraph_number"]=5
        with self.assertRaisesRegex(ProfileBlocked,"EXISTING_FACT_REVIEW_PARAGRAPH_ORDER_CHANGED"):
            three_original_faq_preflight(self.profile,review=review)

    def test_56_changed_official_source_excerpt_count_blocks(self):
        from hobby_rule_profile_preflight import SOURCE_AUDIT
        audit=load(SOURCE_AUDIT)
        audit["sources"][0]["excerpt_count"] += 1
        with self.assertRaisesRegex(ProfileBlocked,
            "REAL_OWNER_SOURCE_EXCERPT_COUNTS_DIFFER_FROM_ARTICLE_REVIEW"):
            three_original_faq_preflight(self.profile,source_owner_report=audit)

    def test_57_forged_positive_research_owner_status_blocks(self):
        from hobby_rule_profile_preflight import SOURCE_AUDIT
        audit=load(SOURCE_AUDIT)
        audit["research_complete"]=True
        with self.assertRaisesRegex(ProfileBlocked,
            "REAL_SOURCE_OWNER_RECEIPT_MISSING_OR_UNTRUSTWORTHY"):
            three_original_faq_preflight(self.profile,source_owner_report=audit)

    def test_58_new_unreviewed_source_in_article_blocks(self):
        from hobby_rule_profile_preflight import DRAFT
        altered=load(DRAFT)
        altered["articles"][0]["sources"].append("https://example.invalid/new-source")
        with self.assertRaisesRegex(ProfileBlocked,
            "EXISTING_ARTICLE_SOURCES_NOT_IDENTICAL_TO_REAL_OWNER_RECEIPT"):
            three_original_faq_preflight(self.profile,draft=altered)


    def test_59_original_user_kite_model_merksatz_is_optional_design_owned(self):
        from hobby_rule_profile_preflight import RULE_DIR
        shared=json.loads((RULE_DIR/"05_GEMEINSAME_REGELN.json").read_text())
        x=shared["single_owner_nonrule_context"]["optional_reader_elements"]
        self.assertIn("HD003_DESIGN",x["authority"])
        self.assertTrue(x["same_single_editorial_owner"])
        self.assertIn("Optional",x["merksatz"])
        self.assertEqual(self.profile["shared_rule_count_once"],12)

    def test_60_all_five_specific_rule_counts_updated_without_QA_approval(self):
        self.assertEqual([len(p["own_type_rule_ids"]) for p in self.profile["profiles"]],
                         [6,5,6,7,7])
        self.assertEqual(self.profile["type_specific_rule_count_total"],31)
        self.assertEqual(len(set(sum((p["own_type_rule_ids"] for p in
                            self.profile["profiles"]),[]))),31)
        self.assertFalse(self.profile["approved_hobby_values"])
        self.assertFalse(self.profile["full_121_owner_QA_executed"])

    def test_61_original_three_real_FAQ_still_not_forced_into_artificial_sections(self):
        self.assertEqual(self.preview["sample_count"],3)
        self.assertEqual([r["original_type"] for r in self.preview["rows"]],
                         ["FAQ"]*3)
        self.assertTrue(all(not r["own_editorial_targets_match"] for r in
                            self.preview["rows"]))
        self.assertFalse(self.preview["research_complete"])
        self.assertEqual(self.preview["hard_rules_executed_as_121_QA"],0)

    def test_62_changed_shared_original_general_values_binding_blocks(self):
        changed=copy.deepcopy(self.books)
        changed[COMMON]["general_text_rule_inheritance"]["values_git_blob_sha"]="0"*40
        with self.assertRaisesRegex(ProfileBlocked,"UNCHANGED_GENERAL_TEXT_RULE_INHERITANCE_REQUIRED"):
            compile_candidate(books=changed)

    def test_63_added_hobby_word_override_is_forbidden(self):
        changed=copy.deepcopy(self.books)
        changed["HOBBY_FAQ.json"]["format_guidance"]["words"]=[500,800]
        with self.assertRaisesRegex(ProfileBlocked,"HOBBY_FORMAL_OVERRIDE_FORBIDDEN"):
            compile_candidate(books=changed)

    def test_64_original_K0_FAQ_block_names_are_never_Hobby_type_values(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        self.assertTrue(audit["foreign_FAQ_required_blocks_never_inherited"])
        self.assertTrue(audit["hobby_FAQ_structure_rule_waits_for_existing_type_owner"])
        row=next(x for x in audit["rule_rows"]
                 if x["rule_id"]=="structure.required_blocks")
        self.assertEqual(row["status"],"HOBBY_ARTICLE_TYPE_STRUCTURE_OWNER_NOT_EXECUTED")
        self.assertFalse(row["original_hobby_actual_121_qa_pass"])


class ExistingHobbyTitleKeywordIntentRegression(unittest.TestCase):
    """The original title decision is upstream, not another K-Multi matcher."""

    @classmethod
    def setUpClass(cls):
        from portal_auto.kmulti_portal_entry import (verify_source, load_registry,
            original_title_handoff_results, UPSTREAM_TITLE_RULE_IDS, EntryBlocked)
        cls.verify = staticmethod(verify_source)
        cls.handoff = staticmethod(original_title_handoff_results)
        cls.blocked = EntryBlocked
        cls.title_ids = UPSTREAM_TITLE_RULE_IDS
        root = Path(__file__).resolve().parents[1]
        cls.package = load(root / 'kmulti_inbox' /
            '20261130-hobbydepot-12-user-original-wordpress.json')
        cls.registry = load_registry(root / 'offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json')
        cls.rules = load(root / 'offline_rules/shared/RULE_CATALOG.json')['rules']

    def test_all_twelve_real_original_hobby_titles_remain_unchanged(self):
        routed=self.verify(self.package,self.registry)
        self.assertEqual(len(routed['items']),12)
        self.assertEqual([x['original_five_fields'] for x in routed['items']],
                         self.package['k0_intake']['items'])
        receipt=self.package['word_press_order_receipt']
        for issuer in receipt['items']:
            result=self.handoff(self.rules,receipt,issuer)
            self.assertEqual(set(result),self.title_ids)
            for status,proof in result.values():
                self.assertEqual(status,'NOT_APPLICABLE')
                self.assertEqual(proof['original_five_fields'],issuer['metadata_binding'])
                self.assertFalse(proof['semantic_rechecked_here'])

    def test_changed_title_still_rejected(self):
        changed=copy.deepcopy(self.package)
        changed['k0_intake']['items'][0]['title']+=' verändert'
        with self.assertRaises(self.blocked):
            self.verify(changed,self.registry)

    def test_changed_keyword_still_rejected(self):
        changed=copy.deepcopy(self.package)
        changed['k0_intake']['items'][0]['target_keyword']+=' verändert'
        with self.assertRaises(self.blocked):
            self.verify(changed,self.registry)

    def test_non_title_rules_still_require_quality_owner(self):
        receipt=self.package['word_press_order_receipt']
        result=self.handoff(self.rules,receipt,receipt['items'][0])
        self.assertEqual(set(result),self.title_ids)
        self.assertNotIn('facts.trace_binding',result)
        self.assertNotIn('lt68.language_zero_unresolved',result)
        self.assertNotIn('wordpress.semantic_category_binding',result)

if __name__=="__main__":
    unittest.main(verbosity=2)
