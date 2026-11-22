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

    def test_11_exact_five_word_targets(self):
        self.assertEqual([p["editorial_targets_ONLY"]["words"] for p in self.profile["profiles"]],
                         [[800,1100],[500,800],[650,950],[850,1100],[700,1100]])

    def test_12_exact_five_h2_targets(self):
        self.assertEqual([p["editorial_targets_ONLY"]["h2"] for p in self.profile["profiles"]],
                         [[3,5],[2,4],[3,5],[3,5],[3,6]])

    def test_13_no_external_horse_hard_word_750_as_FAQ_override(self):
        faq=self.profile["profiles"][1]
        self.assertEqual(faq["editorial_targets_ONLY"]["words"],[500,800])
        self.assertNotIn("hard_total_words_min",faq["editorial_targets_ONLY"])

    def test_14_no_forced_three_internal_links_for_FAQ(self):
        self.assertIn("kein Linkfüllstoff",self.profile["profiles"][1]["editorial_targets_ONLY"]["links"])

    def test_15_faq_table_is_not_mandatory(self):
        self.assertEqual(self.profile["profiles"][1]["editorial_targets_ONLY"]["tables"],"Keine Pflichttabelle.")

    def test_16_real_three_faq_metadata_match(self):
        self.assertEqual(self.preview["sample_count"],3)
        self.assertTrue(all(p["original_type"]=="FAQ" for p in self.preview["rows"]))

    def test_17_current_three_FAQ_meet_only_editorial_targets(self):
        self.assertTrue(all(p["own_editorial_targets_match"] for p in self.preview["rows"]))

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
        with self.assertRaisesRegex(ProfileBlocked,"UNAPPROVED_HARD_VALUES_OR_INVALID_TARGETS"):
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


    def test_37_foreign_750_word_floor_is_incompatible_with_real_three_FAQ(self):
        field="words.hard_total_range"
        self.assertTrue(all(
            row["read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA"][field]
            for row in self.preview["rows"]))
        self.assertTrue(self.preview["legacy_horse_values_never_imported_or_enforced"])

    def test_38_foreign_h2_and_paragraph_floors_not_inherited(self):
        for field in ("structure.h2_floor","structure.paragraph_floor"):
            self.assertTrue(all(
                row["read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA"][field]
                for row in self.preview["rows"]))

    def test_39_foreign_exact_3_links_and_old_blocks_not_inherited(self):
        for field in ("links.visible_exact","structure.required_blocks"):
            self.assertTrue(all(
                row["read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA"][field]
                for row in self.preview["rows"]))

    def test_40_foreign_inline_trace_marker_not_treated_as_signed_research(self):
        self.assertTrue(all(row[
            "read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA"
        ]["facts.trace_required"] for row in self.preview["rows"]))
        self.assertFalse(self.profile["real_facts_owner_approved"])

    def test_41_hobby_FAQ_no_compulsory_table_vs_horse_conditional(self):
        for row in self.preview["rows"]:
            v=row["read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA"]["table.presence_policy"]
            self.assertTrue(v["collision"])
            self.assertTrue(v["not_a_current_article_failure"])
            self.assertEqual(v["hobby_only"],"Keine Pflichttabelle.")

    def test_42_no_horse_rule_can_be_promoted_to_approved_hobby_hard_rule(self):
        self.assertTrue(self.preview["legacy_diagnostics_approve_no_hobby_rule"])
        self.assertEqual(self.preview["cross_portal_policy_conflicts_per_article"],7)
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

    def test_45_seven_old_foreign_hard_limits_are_explicitly_unapproved(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        rows=[r for r in audit["rule_rows"] if
              r["status"]=="HOBBY_SPECIFIC_HARD_POLICY_VALUES_NOT_APPROVED"]
        self.assertEqual(len(rows),7)
        self.assertEqual({r["rule_id"] for r in rows},
                         set(audit["seven_old_cross_portal_hard_value_conflicts"]))
        self.assertTrue(all(r["classification"]=="HARD" for r in rows))

    def test_46_language_tool_owner_receipt_is_not_full_QA(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        row=next(r for r in audit["rule_rows"]
                 if r["rule_id"]=="lt68.language_zero_unresolved")
        self.assertEqual(row["status"],
                         "CURRENT_REAL_LANGUAGE_EVIDENCE_ONLY_NOT_FINAL_QA")
        self.assertFalse(row["original_hobby_actual_121_qa_pass"])
        self.assertTrue(audit["actual_LanguageTool_is_not_signed_full_QA"])

    def test_47_original_K0_code_only_read_for_implementation_references(self):
        audit=produce()["actual_121_owner_readiness_audit"]
        self.assertGreaterEqual(audit["legacy_K0_Python_files_read_only"],20)
        self.assertEqual(
            audit["legacy_exact_id_literals_found_in_original_K0_reference"]+
            audit["legacy_exact_id_literals_NOT_found_in_original_K0_reference"],121)
        self.assertTrue(audit[
            "absence_of_exact_literal_does_not_prove_rule_unimplemented"])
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
        self.assertTrue(all(r["own_editorial_targets_match"] for r in
                            self.preview["rows"]))
        self.assertFalse(self.preview["research_complete"])
        self.assertEqual(self.preview["hard_rules_executed_as_121_QA"],0)

if __name__=="__main__":
    unittest.main(verbosity=2)
