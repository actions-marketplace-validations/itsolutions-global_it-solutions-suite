"""
NexusShield Automated Test Suite
Validates secret interception, dependency vulnerability reconciliation, health scoring, and CLI execution.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from nexusshield.dependencies import DependencyScanner
from nexusshield.sarif import to_sarif
from nexusshield.scanner import NexusScanner
from nexusshield.scorer import compute_security_score
from nexusshield.secrets import SecretScanner, calculate_shannon_entropy, is_placeholder, redact_secret


class NexusShieldScannerTests(unittest.TestCase):
    """Core scanner validation test suite."""

    def setUp(self):
        self.scanner = NexusScanner()
        self.secret_scanner = SecretScanner()
        self.dep_scanner = DependencyScanner()

    def test_01_aws_credential_detection(self):
        """Verifies detection of AWS Access Key and Secret Key."""
        sample_code = """
        # AWS deployment configuration
        aws_access_key_id = "AKIAIOSFODNN7EXAMPLE"
        aws_secret_access_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
        """
        findings = self.secret_scanner.scan_content(sample_code, "aws_config.py")
        self.assertGreaterEqual(len(findings), 1)
        key_finding = next((f for f in findings if f["id"] == "SEC-AWS-KEY"), None)
        self.assertIsNotNone(key_finding)
        self.assertEqual(key_finding["severity"], "Critical")
        self.assertIn("AKIA", key_finding["redacted_secret"])
        self.assertNotIn("AKIAIOSFODNN7EXAMPLE", key_finding["redacted_secret"])

    def test_02_openai_and_stripe_detection(self):
        """Verifies detection of OpenAI and Stripe live production keys."""
        dummy_stripe = "sk_" + "live_51A2B3C4D5E6F7G8H9I0J1K2L3M"
        sample = f"""
        OPENAI_API_KEY = "sk-proj-9aB8c7D6e5F4g3H2i1J0kLmNoPqRsTuVwXyZ"
        STRIPE_SECRET = "{dummy_stripe}"
        """
        findings = self.secret_scanner.scan_content(sample, "env.py")
        rule_ids = [f["id"] for f in findings]
        self.assertIn("SEC-OPENAI-KEY", rule_ids)
        self.assertIn("SEC-STRIPE-KEY", rule_ids)

        for f in findings:
            self.assertEqual(f["severity"], "Critical")
            # Secrets must be redacted
            self.assertIn("...", f["redacted_secret"])

    def test_02b_vercel_cloudflare_npm_detection(self):
        """Verifies detection of Vercel, Cloudflare, and npm tokens."""
        vcp = "vcp_" + "AbCdEfGhIjKlMnOpQrStUvWx"
        cfat = "cfat_" + "1234567890abcdef1234567890abcdef"
        npm_t = "npm_" + "ZyXwVuTsRqPoNmLkJiHgFeDcBa987654"
        sample = f"VERCEL_TOKEN={vcp}\nCF_API_TOKEN={cfat}\nNPM_TOKEN={npm_t}\n"
        findings = self.secret_scanner.scan_content(sample, ".env")
        ids = [f["id"] for f in findings]
        self.assertIn("SEC-VERCEL-TOKEN", ids)
        self.assertIn("SEC-CLOUDFLARE-TOKEN", ids)
        self.assertIn("SEC-NPM-TOKEN", ids)

    def test_03_github_and_private_key_detection(self):
        """Verifies detection of GitHub PAT and RSA Private Key header."""
        sample = """
        GITHUB_TOKEN="ghp_1234567890abcdefghijklmnopqrstuvwxyz"
        -----BEGIN RSA PRIVATE KEY-----
        MIIEowIBAAKCAQEA0Y...
        -----END RSA PRIVATE KEY-----
        """
        findings = self.secret_scanner.scan_content(sample, "keys.env")
        rule_ids = [f["id"] for f in findings]
        self.assertIn("SEC-GITHUB-PAT", rule_ids)
        self.assertIn("SEC-PRIVATE-KEY", rule_ids)

    def test_04_database_connection_string_detection(self):
        """Verifies detection of database URIs with exposed credentials."""
        sample = 'DATABASE_URL = "postgres://admin:SuperSecretPass123!@db.internal.corp:5432/production"'
        findings = self.secret_scanner.scan_content(sample, "database.py")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "SEC-DB-URI")
        self.assertEqual(findings[0]["severity"], "Critical")

    def test_05_entropy_and_redaction(self):
        """Validates Shannon entropy calculation and safe credential redaction."""
        # Low entropy repetitive string
        low_ent = calculate_shannon_entropy("aaaaaaaaaaaaaaa")
        self.assertLess(low_ent, 1.0)

        # High entropy random string
        high_ent = calculate_shannon_entropy("a8F#9xK2$mP5!qL9@vR4*tY7")
        self.assertGreater(high_ent, 4.0)

        # Redaction verification
        raw_token = "sk_" + "live_abcdef1234567890abcdef123456"
        redacted = redact_secret(raw_token)
        self.assertNotEqual(raw_token, redacted)
        self.assertIn("...", redacted)
        self.assertTrue(redacted.startswith("sk_liv"))

    def test_06_placeholder_and_ignore_directives(self):
        """Validates that template placeholders and nexus-ignore comments are bypassed."""
        sample_code = """
        API_KEY = "YOUR_API_KEY_HERE"
        # nexus-ignore: secret-scan
        EXEMPT_KEY = "sk-proj-RealSecretKeyThatIsExemptFromAudit123456"
        """
        findings = self.secret_scanner.scan_content(sample_code, "config.py")
        self.assertEqual(len(findings), 0)

    def test_07_dependency_requirements_txt_vulnerabilities(self):
        """Validates Python requirements.txt vulnerability parsing."""
        req_content = """
        requests==2.25.1
        urllib3==1.25.10
        pillow==9.5.0
        pyyaml==5.3
        fastapi==0.110.0
        """
        findings = self.dep_scanner.scan_manifest("requirements.txt", req_content)
        self.assertGreaterEqual(len(findings), 3)

        cve_ids = [f["id"] for f in findings]
        self.assertIn("CVE-2023-32681", cve_ids)  # requests
        self.assertIn("CVE-2023-45803", cve_ids)  # urllib3
        self.assertIn("CVE-2024-28219", cve_ids)  # pillow
        self.assertIn("CVE-2020-14343", cve_ids)  # pyyaml

        # Check safe upgrade recommendations
        req_finding = next(f for f in findings if f["id"] == "CVE-2023-32681")
        self.assertEqual(req_finding["safe_version"], "2.31.0")

    def test_08_dependency_package_json_vulnerabilities(self):
        """Validates Node.js package.json vulnerability parsing."""
        pkg_json = json.dumps({
            "name": "enterprise-web",
            "dependencies": {
                "lodash": "4.17.15",
                "jsonwebtoken": "8.5.1",
                "axios": "0.21.1",
                "react": "18.2.0"
            }
        })
        findings = self.dep_scanner.scan_manifest("package.json", pkg_json)
        self.assertEqual(len(findings), 3)

        cve_ids = [f["id"] for f in findings]
        self.assertIn("CVE-2020-8203", cve_ids)   # lodash
        self.assertIn("CVE-2022-23529", cve_ids)  # jsonwebtoken
        self.assertIn("CVE-2021-3749", cve_ids)   # axios

    def test_09_security_health_scoring_and_grades(self):
        """Validates dynamic score calculation, letter grades, and compliance status."""
        # 0 findings -> A+ 100/100
        clean_score = compute_security_score([])
        self.assertEqual(clean_score["score"], 100.0)
        self.assertEqual(clean_score["grade"], "A+")
        self.assertEqual(clean_score["compliance"]["owasp_top_10"], "PASS")

        # 1 Critical finding -> 100 - 25 = 75 (Grade C)
        crit_finding = [{"severity": "Critical"}]
        c_score = compute_security_score(crit_finding)
        self.assertEqual(c_score["score"], 75.0)
        self.assertEqual(c_score["grade"], "C")
        self.assertEqual(c_score["compliance"]["owasp_top_10"], "FAIL")

        # 1 Critical + 2 High + 1 Medium -> 100 - 25 - 20 - 3 = 52 (Grade F)
        mixed = [{"severity": "Critical"}, {"severity": "High"}, {"severity": "High"}, {"severity": "Medium"}]
        f_score = compute_security_score(mixed)
        self.assertEqual(f_score["score"], 52.0)
        self.assertEqual(f_score["grade"], "F")

    def test_10_full_directory_scan_lifecycle(self):
        """Validates recursive directory audit workflow with mixed code and manifest files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Clean python file
            (temp_path / "app.py").write_text("def hello():\n    return 'Hello World'\n", encoding="utf-8")

            # File with leaked key
            (temp_path / "auth.py").write_text(
                'OPENAI_API_KEY = "sk-proj-9876543210abcdefghijklmnopqrs"\n',
                encoding="utf-8"
            )

            # Vulnerable requirements.txt
            (temp_path / "requirements.txt").write_text("requests==2.20.0\n", encoding="utf-8")

            # Run full directory scan
            result = self.scanner.scan_directory(temp_path)

            self.assertEqual(result["files_scanned"], 3)
            self.assertGreaterEqual(len(result["findings"]), 2)
            self.assertLess(result["score"], 90.0)
            self.assertIn("remediation_tips", result)

    def test_11_cli_scan_json_and_exit_code(self):
        """Validates CLI invocation with JSON output and exit code enforcement."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            # Write file with a critical secret
            (temp_path / "secret.py").write_text(
                'TOKEN = "sk-proj-testKeyVal1234567890abcdefghijklmn"\n',
                encoding="utf-8"
            )

            # Run python main.py scan <path> --json
            cmd = [sys.executable, str(BASE_DIR / "main.py"), "scan", str(temp_path), "--json"]
            proc = subprocess.run(cmd, capture_output=True, text=True)

            # Should exit with code 1 due to Critical finding
            self.assertEqual(proc.returncode, 1)

            # Parse JSON output
            data = json.loads(proc.stdout)
            self.assertIn("score", data)
            self.assertIn("findings", data)
            self.assertEqual(data["counts"]["Critical"], 1)

    def test_12_modern_ai_saas_and_jwt_secret_patterns(self):
        """Validates detection of Anthropic, GitLab PAT, SendGrid, and JWT Bearer credentials."""
        ant_tok = "sk-" + "ant-api03-abcdefghijklmnopqrstuvwxyz123456"
        gl_tok = "glpat-" + "1234567890abcdefghijklmnop"
        sg_tok = "SG." + "abcdefghijklmnop" + "." + "1234567890abcdefghijklmnop"
        jwt_tok = "eyJ" + "hbGciOiJIUzI1NiJ9" + ".eyJ" + "zdWIiOiIxMjM0NTY3ODkwIn0" + ".Sfl" + "KxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        sample = (
            f'ANTHROPIC_API_KEY = "{ant_tok}"\n'
            f'GITLAB_TOKEN = "{gl_tok}"\n'
            f'SENDGRID_KEY = "{sg_tok}"\n'
            f'AUTH_BEARER = "{jwt_tok}"\n'
        )
        findings = self.secret_scanner.scan_content(sample, "saas_secrets.py")
        rule_ids = {f["id"] for f in findings}
        self.assertIn("SEC-ANTHROPIC-KEY", rule_ids)
        self.assertIn("SEC-GITLAB-PAT", rule_ids)
        self.assertIn("SEC-SENDGRID-KEY", rule_ids)
        self.assertIn("SEC-JWT-BEARER", rule_ids)

    def test_13_huggingface_supabase_and_groq_tokens(self):
        """Validates detection of Hugging Face, Supabase secret, and Groq API tokens."""
        hf_tok = "hf_" + "AbCdEfGhIjKlMnOpQrStUvWxYz12345678"
        sb_tok = "sb_secret_" + "1234567890abcdefghijklmnop"
        gsk_tok = "gsk_" + "AbCdEfGhIjKlMnOpQrStUvWxYz1234567890abcdefghij"
        sample = f'HF="{hf_tok}"\nSB="{sb_tok}"\nGROQ="{gsk_tok}"\n'
        findings = self.secret_scanner.scan_content(sample, "ai_cloud.env")
        rule_ids = {f["id"] for f in findings}
        self.assertIn("SEC-HUGGINGFACE-TOKEN", rule_ids)
        self.assertIn("SEC-SUPABASE-SECRET", rule_ids)
        self.assertIn("SEC-GROQ-KEY", rule_ids)

    def test_14_nextjs_and_fastapi_cves(self):
        """Validates offline CVE matching for Next.js and FastAPI advisories."""
        pkg = json.dumps({"dependencies": {"next": "14.0.0"}})
        req = "fastapi==0.109.0\n"
        pkg_cves = [f["id"] for f in self.dep_scanner.scan_manifest("package.json", pkg)]
        req_cves = [f["id"] for f in self.dep_scanner.scan_manifest("requirements.txt", req)]
        self.assertIn("CVE-2024-34351", pkg_cves)
        self.assertIn("CVE-2024-24762", req_cves)

    def test_15_sarif_schema_rule_dedup_and_redaction(self):
        """Validates SARIF 2.1.0 conversion, rule deduplication, severity mapping, and zero raw-secret leakage."""
        tok_prefix = "vcp_"
        tok_a = tok_prefix + "1234567890abcdefghijklmnopqr"
        tok_b = tok_prefix + "zyxwvutsrqponmlkjihgfedcba98"
        raw_result = {
            "findings": [
                {
                    "id": "SEC-VERCEL-TOKEN",
                    "title": "Vercel Access Token",
                    "severity": "Critical",
                    "category": "Cloud Credentials",
                    "type": "secret_leak",
                    "file": "C:\\repo\\sub\\env_a.py",
                    "line": 4,
                    "redacted_secret": redact_secret(tok_a),
                    "description": "Exposed Vercel access token.",
                    "remediation": "Revoke token.",
                },
                {
                    "id": "SEC-VERCEL-TOKEN",
                    "title": "Vercel Access Token",
                    "severity": "Critical",
                    "category": "Cloud Credentials",
                    "type": "secret_leak",
                    "file": "C:\\repo\\sub\\env_b.py",
                    "line": 12,
                    "redacted_secret": redact_secret(tok_b),
                    "description": "Exposed Vercel access token.",
                    "remediation": "Revoke token.",
                },
                {
                    "id": "CVE-2024-22195",
                    "title": "Vulnerable Dependency: jinja2 3.1.2 (CVE-2024-22195)",
                    "severity": "Medium",
                    "category": "Known Dependency CVE",
                    "type": "cve_vulnerability",
                    "file": "requirements.txt",
                    "line": 3,
                    "installed_version": "3.1.2",
                    "safe_version": "3.1.3",
                    "description": "XSS via xmlattr filter.",
                    "remediation": "Upgrade jinja2 to >=3.1.3.",
                },
            ]
        }
        sarif = to_sarif(raw_result)
        sarif_text = json.dumps(sarif)
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertIn("sarif-2.1.0", sarif["$schema"])
        self.assertEqual(sarif["runs"][0]["tool"]["driver"]["name"], "NexusShield")
        # 3 findings across 2 distinct rules -> deduplicated to 2 rules
        rules = sarif["runs"][0]["tool"]["driver"]["rules"]
        self.assertEqual(len(rules), 2)
        results = sarif["runs"][0]["results"]
        self.assertEqual(len(results), 3)
        self.assertEqual(results[0]["level"], "error")
        self.assertEqual(results[2]["level"], "warning")
        self.assertEqual(results[0]["locations"][0]["physicalLocation"]["artifactLocation"]["uri"], "C:/repo/sub/env_a.py")
        self.assertEqual(results[0]["locations"][0]["physicalLocation"]["region"]["startLine"], 4)
        self.assertNotIn(tok_a, sarif_text)
        self.assertNotIn(tok_b, sarif_text)

    def test_16_cli_scan_sarif_output(self):
        """Validates `main.py scan --sarif` writes valid SARIF 2.1.0 even when Critical findings cause exit 1."""
        tok = "cfat_" + "1234567890abcdefghijklmnopqrstuvwxyz1234"
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            src_dir = temp_path / "app"
            src_dir.mkdir()
            (src_dir / "config.py").write_text(f'CF_TOKEN = "{tok}"\n', encoding="utf-8")
            sarif_out = temp_path / "reports" / "nexus.sarif"

            cmd = [
                sys.executable,
                str(BASE_DIR / "main.py"),
                "scan",
                str(src_dir),
                "--sarif",
                str(sarif_out),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            self.assertTrue(sarif_out.exists(), "SARIF output file should be written even on failure exit")

            parsed = json.loads(sarif_out.read_text(encoding="utf-8"))
            self.assertEqual(parsed["version"], "2.1.0")
            results = parsed["runs"][0]["results"]
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["ruleId"], "SEC-CLOUDFLARE-TOKEN")
            self.assertEqual(
                results[0]["locations"][0]["physicalLocation"]["artifactLocation"]["uri"],
                "config.py",
            )
            self.assertNotIn(tok, sarif_out.read_text(encoding="utf-8"))

    def test_17_pyproject_toml_and_go_mod_cves(self):
        """Validates offline CVE scanning of pyproject.toml (PEP 621 + Poetry) and go.mod with accurate lines."""
        with tempfile.TemporaryDirectory() as temp_dir:
            tp = Path(temp_dir)
            (tp / "pyproject.toml").write_text(
                '[project]\nname = "svc"\ndependencies = [\n  "starlette==0.38.0",\n]\n\n[tool.poetry.dependencies]\nrequests = "^2.20.0"\n',
                encoding="utf-8",
            )
            (tp / "go.mod").write_text(
                'module example.com/app\n\ngo 1.22\n\nrequire (\n\tgolang.org/x/net v0.15.0\n\tgolang.org/x/crypto v0.29.0\n)\n',
                encoding="utf-8",
            )
            res = self.scanner.scan_directory(tp)
            by_id = {f["id"]: f for f in res["findings"]}
            self.assertIn("CVE-2024-47874", by_id)  # starlette
            self.assertEqual(by_id["CVE-2024-47874"]["line"], 4)
            self.assertIn("CVE-2023-32681", by_id)  # requests
            self.assertEqual(by_id["CVE-2023-32681"]["line"], 8)
            self.assertIn("CVE-2023-44487", by_id)  # golang.org/x/net
            self.assertEqual(by_id["CVE-2023-44487"]["line"], 6)
            self.assertIn("CVE-2024-45337", by_id)  # golang.org/x/crypto
            self.assertEqual(by_id["CVE-2024-45337"]["line"], 7)

    def test_18_package_json_accurate_line_numbers_and_vite_cve(self):
        """Validates package.json Vite CVE-2025-30208 detection and exact 1-based line tracking."""
        pkg = '{\n  "name": "web-app",\n  "devDependencies": {\n    "vite": "^6.1.0"\n  }\n}\n'
        findings = self.dep_scanner.scan_manifest("package.json", pkg)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "CVE-2025-30208")
        self.assertEqual(findings[0]["line"], 4)

    def test_19_sarif_driver_version_matches_release(self):
        """Validates SARIF tool driver version matches NexusShield release version 1.1.1."""
        sarif = to_sarif({"findings": []})
        self.assertEqual(sarif["runs"][0]["tool"]["driver"]["version"], "1.1.1")


if __name__ == "__main__":
    unittest.main()
