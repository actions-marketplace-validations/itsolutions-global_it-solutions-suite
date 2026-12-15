"""
Unit tests for ClauseGuard v1.0 - Local-First Contract, NDA & Legal Redline Risk Scanner.
"""

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from clauseguard.scanner import ContractRiskScanner


class TestClauseGuard(unittest.TestCase):
    """Validates predatory clause detection, safety score calculation, and redline generation."""

    def test_01_predatory_contract_detection_and_redlines(self):
        scanner = ContractRiskScanner()
        bad_contract = (
            "1. Contractor agrees to unlimited liability for all claims.\n"
            "2. Including pre-existing intellectual property shall become the sole property of Client.\n"
            "3. This contract shall automatically renew unless written notice is provided 90 days prior.\n"
            "4. Invoices are payable Net 90 days.\n"
        )
        res = scanner.scan_contract(bad_contract, document_name="Vendor_MSA.txt")
        self.assertEqual(res["findings_count"], 4)
        self.assertLess(res["safety_score"], 50.0)
        self.assertEqual(res["grade"], "F")
        rule_ids = [f["id"] for f in res["findings"]]
        self.assertIn("CLG-UNCAPPED-LIABILITY", rule_ids)
        self.assertIn("CLG-BROAD-IP-GRAB", rule_ids)
        self.assertIn("CLG-AUTO-RENEWAL-TRAP", rule_ids)
        self.assertIn("CLG-DELAYED-PAYMENT-TERMS", rule_ids)
        self.assertTrue(all("PROPOSED REDLINE:" in f["redline_counter_clause"] for f in res["findings"]))

    def test_02_clean_mutual_nda_passes_with_a_plus(self):
        scanner = ContractRiskScanner()
        clean_nda = (
            "MUTUAL NON-DISCLOSURE AGREEMENT\n"
            "1. Both parties agree to hold Confidential Information in strict confidence for 2 years.\n"
            "2. Either party may terminate this Agreement upon 30 days written notice.\n"
            "3. Aggregate liability under this Agreement is capped at $10,000.\n"
        )
        res = scanner.scan_contract(clean_nda, document_name="Mutual_NDA.txt")
        self.assertEqual(res["findings_count"], 0)
        self.assertEqual(res["safety_score"], 100.0)
        self.assertEqual(res["grade"], "A+")
        self.assertEqual(res["verdict"], "SAFE TO SIGN")

    def test_03_international_and_nda_residuals_rules(self):
        scanner = ContractRiskScanner()
        intl_contract = (
            "1. Receiving Party may freely use any ideas retained in the unaided memory of its personnel.\n"
            "2. Vendor may use customer data to train AI and machine learning models without restriction.\n"
            "3. Supplier shall exclude all liability for breach of statutory warranties.\n"
            "4. Contractor shall be restrained from exercising a lawful profession in India for 3 years.\n"
            "5. This Agreement is governed by California law and Contractor shall not compete for 2 years.\n"
        )
        res = scanner.scan_contract(intl_contract, document_name="CrossBorder_MSA.txt")
        ids = {f["id"] for f in res["findings"]}
        self.assertIn("CLG-NDA-RESIDUALS-MEMORY", ids)
        self.assertIn("CLG-EU-GDPR-AI-TRAINING", ids)
        self.assertIn("CLG-UK-UCTA-EXCLUSION", ids)
        self.assertIn("CLG-IN-SECTION27-RESTRAINT", ids)
        self.assertIn("CLG-CA-16600-NONCOMPETE", ids)

    def test_04_saas_subprocessor_and_data_lockin_rules(self):
        scanner = ContractRiskScanner()
        saas_tos = (
            "1. Vendor may engage new sub-processors without prior notice.\n"
            "2. Vendor has no obligation to export customer data upon termination.\n"
        )
        res = scanner.scan_contract(saas_tos, document_name="SaaS_ToS.txt")
        ids = {f["id"] for f in res["findings"]}
        self.assertIn("CLG-UNILATERAL-SUBPROCESSOR-CHANGE", ids)
        self.assertIn("CLG-DATA-LOCKIN-NO-EXPORT", ids)

    def test_05_unilateral_terms_and_forced_arbitration_rules(self):
        scanner = ContractRiskScanner()
        contract = (
            "1. Vendor reserves the right to modify pricing at any time without prior notice.\n"
            "2. Disputes require mandatory binding arbitration where Customer waives any right to jury or class action.\n"
        )
        res = scanner.scan_contract(contract, document_name="Modern_MSA.txt")
        ids = {f["id"] for f in res["findings"]}
        self.assertIn("CLG-UNILATERAL-TERMS-PRICE-CHANGE", ids)
        self.assertIn("CLG-FORCED-ARBITRATION-FORUM", ids)
        self.assertTrue(all("PROPOSED REDLINE:" in f["redline_counter_clause"] for f in res["findings"]))

    def test_06_cli_markdown_and_json_output_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            contract_file = tmp_path / "sample.txt"
            contract_file.write_text(
                "1. Contractor agrees to unlimited liability for all claims.\n"
                "2. Vendor may change fees at its sole discretion without notice.\n",
                encoding="utf-8",
            )
            md_out = tmp_path / "reports" / "audit.md"
            p_scan = subprocess.run(
                [sys.executable, str(BASE_DIR / "main.py"), "scan", str(contract_file), "--output", str(md_out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_scan.returncode, 0)
            md_text = md_out.read_text(encoding="utf-8")
            self.assertIn("## Detected Clauses & Proposed Redlines", md_text)
            self.assertIn("CLG-UNCAPPED-LIABILITY", md_text)
            self.assertIn("not legal advice", md_text)

            json_out = tmp_path / "reports" / "neg.json"
            p_neg = subprocess.run(
                [sys.executable, str(BASE_DIR / "main.py"), "negotiate", str(contract_file), "--output", str(json_out), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_neg.returncode, 0)
            parsed = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertIn("redlines", parsed)
            self.assertGreaterEqual(len(parsed["redlines"]), 1)


if __name__ == "__main__":
    unittest.main()
