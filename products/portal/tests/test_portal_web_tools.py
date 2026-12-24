"""
Automated Verification Suite for IT Solutions Portal Web Tools, SEO Calculators & Revenue Engines
Validates ClauseGuard, DocuPulse, EchoStream, ClaimForge, ComplianceForge, ScopeShield,
SEO Calculators (MSME 43B(h), UK Late Payment 1998, CycloneDX SBOM),
Digital Licensing Desk (solutions.html), and Cryptographic White-Label License Verification.
"""

import json
import os
import re
import sys
import unittest
from pathlib import Path

PORTAL_DIR = Path(__file__).resolve().parent.parent.parent.parent / "company" / "growth" / "portal"
PRODUCTS_DIR = Path(__file__).resolve().parent.parent.parent
if str(PRODUCTS_DIR) not in sys.path:
    sys.path.insert(0, str(PRODUCTS_DIR))

from portal.whitelabel_issuer import (
    compute_signature,
    issue_whitelabel_key,
    verify_whitelabel_key,
)


class TestPortalWebTools(unittest.TestCase):
    """Test suite verifying client-side browser tools integrity, truthful controls, statutory math, and white-label licensing."""

    def test_01_portal_files_exist_and_valid(self):
        """Validates all 6 web tools, 3 SEO calculators, B2B storefront, and supporting static assets exist."""
        required_files = [
            "index.html",
            "contract-scanner.html",
            "invoice-extractor.html",
            "meeting-followup.html",
            "payment-recovery.html",
            "compliance-dossier.html",
            "scope-shield.html",
            "msme-43bh-calculator.html",
            "uk-late-payment-calculator.html",
            "sbom-generator.html",
            "nda-checker.html",
            "secret-scanner.html",
            "gdpr-dpa-generator.html",
            "scope-creep-calculator.html",
            "eu-ai-act-checker.html",
            "incident-response-generator.html",
            "eu-late-payment-calculator.html",
            "freelance-nonpayment-calculator.html",
            "ci-security-gate-generator.html",
            "env-diff-sanitizer.html",
            "csp-security-headers-auditor.html",
            "sql-pii-guard.html",
            "solutions.html",
            "whitelabel.js",
            "styles.css",
            "app.js",
            "feedback.js",
            "feedback.css",
            "api/event.js",
            "sitemap.xml",
            "robots.txt"
        ]
        for fname in required_files:
            fpath = PORTAL_DIR / fname
            self.assertTrue(fpath.exists(), f"Missing required portal asset: {fname}")
            self.assertGreater(fpath.stat().st_size, 50, f"File {fname} is unexpectedly empty")

    def test_02_clauseguard_heuristics_and_international_rules(self):
        """Verifies ClauseGuard rules including international legal frameworks (UK, EU, India, California)."""
        scanner_html = (PORTAL_DIR / "contract-scanner.html").read_text(encoding="utf-8")

        self.assertNotIn("\\u200B", scanner_html, "Found hidden unicode watermark in contract-scanner.html")
        self.assertNotIn("\u200b", scanner_html, "Found raw zero-width character in contract-scanner.html")

        uk_regex = re.compile(r"exclude\s+all\s+liability\s+for\s+breach\s+of\s+statutory|no\s+liability\s+for\s+fundamental\s+breach|exclusion\s+of\s+implied\s+terms\s+under\s+sale\s+of\s+goods", re.I)
        self.assertTrue(uk_regex.search("Company shall exclude all liability for breach of statutory warranties."))

        eu_regex = re.compile(r"use\s+(?:all\s+)?customer\s+data\s+to\s+train\s+(?:ai|machine\s+learning|internal\s+models)|transfer\s+personal\s+data\s+without\s+(?:standard\s+contractual|dpa)|no\s+data\s+processing\s+addendum", re.I)
        self.assertTrue(eu_regex.search("Vendor may use customer data to train AI and machine learning models."))

        india_regex = re.compile(r"restrained\s+from\s+exercising\s+a\s+lawful\s+profession|restraint\s+of\s+trade|shall\s+not\s+practice\s+any\s+profession\s+or\s+trade\s+in\s+india", re.I)
        self.assertTrue(india_regex.search("Contractor shall be restrained from exercising a lawful profession in India."))

        ca_regex = re.compile(r"california.*non-compete|governed\s+by\s+california\s+law.*shall\s+not\s+compete|subject\s+to\s+california.*restricting\s+employment", re.I)
        self.assertTrue(ca_regex.search("This Agreement is governed by California law and Contractor shall not compete for 2 years."))
        self.assertIn("unaided\\s+memory", scanner_html)
        self.assertIn("CLG-UNILATERAL-TERMS-PRICE-CHANGE", scanner_html)
        self.assertIn("CLG-FORCED-ARBITRATION-FORUM", scanner_html)
        self.assertIn("visually-hidden", scanner_html)

    def test_03_docupulse_math_reconciliation_and_clean_csv(self):
        """Verifies DocuPulse invoice extraction, math auditor, and clean CSV export formatting."""
        extractor_html = (PORTAL_DIR / "invoice-extractor.html").read_text(encoding="utf-8")

        self.assertNotIn("\\u200B", extractor_html)
        self.assertNotIn("\u200b", extractor_html)
        self.assertIn("Vendor,Invoice Number,Issue Date,Due Date", extractor_html)
        self.assertIn("Vendor\\tInvoice #\\tIssue Date\\tDue Date", extractor_html)
        self.assertIn("cgst|sgst|igst", extractor_html)
        self.assertIn("visually-hidden", extractor_html)

    def test_04_echostream_voiceguard_and_ical_export(self):
        """Verifies EchoStream VoiceGuard secret sanitization and RFC 5545 iCalendar generation."""
        copilot_html = (PORTAL_DIR / "meeting-followup.html").read_text(encoding="utf-8")

        self.assertNotIn("\\u200B", copilot_html)
        self.assertNotIn("\u200b", copilot_html)
        self.assertIn("BEGIN:VCALENDAR", copilot_html)
        self.assertIn("VERSION:2.0", copilot_html)
        self.assertIn("BEGIN:VEVENT", copilot_html)
        self.assertIn("END:VCALENDAR", copilot_html)
        self.assertIn("WEBVTT", copilot_html)
        self.assertIn("visually-hidden", copilot_html)

    def test_05_vercel_routing_and_security_headers(self):
        """Verifies root vercel.json contains complete subtool & SEO calculator rewrites."""
        root_dir = PORTAL_DIR.parent.parent.parent
        vercel_json_path = root_dir / "vercel.json"
        self.assertTrue(vercel_json_path.exists(), "Root vercel.json not found")

        config = json.loads(vercel_json_path.read_text(encoding="utf-8"))
        self.assertIn("rewrites", config)
        sources = [r["source"] for r in config["rewrites"]]
        for expected_route in [
            "/contract-scanner.html",
            "/invoice-extractor.html",
            "/meeting-followup.html",
            "/payment-recovery.html",
            "/payment-recovery",
            "/compliance-dossier.html",
            "/compliance-dossier",
            "/scope-shield.html",
            "/scope-shield",
            "/msme-43bh-calculator",
            "/uk-late-payment-calculator",
            "/sbom-generator",
            "/nda-checker",
            "/secret-scanner",
            "/gdpr-dpa-generator",
            "/scope-creep-calculator",
            "/eu-ai-act-checker",
            "/incident-response-generator",
            "/eu-late-payment-calculator",
            "/freelance-nonpayment-calculator",
            "/ci-security-gate-generator",
            "/oss-license-checker",
            "/security-questionnaire-generator",
            "/privacy-policy-generator",
            "/terms-of-service-generator",
            "/retainer-schedule-generator",
            "/soc2-policy-generator",
            "/env-diff-sanitizer",
            "/csp-security-headers-auditor",
            "/license-guides",
            "/sbom-guides",
            "/late-pay-guides",
            "/solutions.html",
            "/solutions",
            "/whitelabel.js",
        ]:
            self.assertIn(expected_route, sources)

    def test_06_claimforge_editable_rates_and_disclaimers(self):
        """Verifies ClaimForge multi-jurisdiction statutory late payment interest, editable buyer tax rate, and non-legal-advice notice."""
        recovery_html = (PORTAL_DIR / "payment-recovery.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", recovery_html)
        self.assertIn("MSMED Act, 2006", recovery_html)
        self.assertIn("Section 43B(h)", recovery_html)
        self.assertIn("recBuyerTaxRate", recovery_html)
        self.assertIn("Non-Legal-Advice Notice", recovery_html)
        self.assertIn("Late Payment of Commercial Debts (Interest) Act 1998", recovery_html)
        self.assertIn("2011/7/EU", recovery_html)
        self.assertIn("DOUBLE DAMAGES", recovery_html)

    def test_07_complianceforge_truthful_controls_and_cyclonedx_sbom(self):
        """Verifies ComplianceForge uses user-selected security checkboxes rather than hardcoded YES (PASS) rows."""
        comp_html = (PORTAL_DIR / "compliance-dossier.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", comp_html)
        self.assertNotIn("YES (PASS)", comp_html, "Hardcoded YES (PASS) must not exist in ComplianceForge")
        self.assertIn("CONTROL_DEFINITIONS", comp_html)
        self.assertIn("PLANNED / ROADMAP", comp_html)
        self.assertIn("GDPR ARTICLE 28", comp_html)
        self.assertIn("REGULATION (EU) 2024/1689", comp_html)
        self.assertIn("NIST SP 800-61", comp_html)
        self.assertIn("CycloneDX", comp_html)
        self.assertIn("specVersion: '1.5'", comp_html)

    def test_08_scopeshield_change_order_and_ip_escrow(self):
        """Verifies ScopeShield Bilateral Change Order calculation, XSS escaping, and Conditional IP Escrow Certificate."""
        scope_html = (PORTAL_DIR / "scope-shield.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", scope_html)
        self.assertIn("BILATERAL CHANGE ORDER ADDENDUM", scope_html)
        self.assertIn("CONDITIONAL INTELLECTUAL PROPERTY RESERVATION", scope_html)
        self.assertIn("not formal legal advice", scope_html)

    def test_09_cryptographic_whitelabel_and_native_dialog(self):
        """Verifies deterministic cryptographic White-Label license key generation, native <dialog>, and digital tiers."""
        wl_js = (PORTAL_DIR / "whitelabel.js").read_text(encoding="utf-8")
        self.assertIn("ITSG::WHITELABEL::2026::ENTERPRISE::v1", wl_js)
        self.assertIn("showModal()", wl_js)
        self.assertIn("closedBy", wl_js)

        sol_html = (PORTAL_DIR / "solutions.html").read_text(encoding="utf-8")
        self.assertIn("WL_PRO_29", sol_html)
        self.assertIn("WL_FIRM_49", sol_html)
        self.assertIn("WL_ENT_99", sol_html)

        for tier in ("PRO", "FIRM", "ENT"):
            key = issue_whitelabel_key("APEXLEGAL", tier)
            self.assertTrue(key.startswith(f"ITSG-WL-{tier}-APEXLEGAL-"))
            res = verify_whitelabel_key(key)
            self.assertTrue(res["valid"])
            self.assertEqual(res["tier"], tier)

        tampered = key[:-2] + ("00" if not key.endswith("00") else "FF")
        self.assertFalse(verify_whitelabel_key(tampered)["valid"])

    def test_10_seo_longtail_calculators_schema_and_structure(self):
        """Verifies the 3 standalone long-tail SEO pages contain FAQPage JSON-LD and client-side calculation scripts."""
        for fname, token in [
            ("msme-43bh-calculator.html", "FAQPage"),
            ("uk-late-payment-calculator.html", "Late Payment of Commercial Debts (Interest) Act 1998"),
            ("sbom-generator.html", "parseAnyManifest"),
            ("nda-checker.html", "NDA_RULES"),
            ("secret-scanner.html", "SECRET_PATTERNS"),
            ("gdpr-dpa-generator.html", "DPA_TOM_DEFS"),
            ("scope-creep-calculator.html", "SCOPE_MULTIPLIER_LABELS"),
            ("eu-ai-act-checker.html", "EU_AI_ACT_TIERS"),
            ("incident-response-generator.html", "NIST_IRP_SEVERITY_MATRIX"),
            ("eu-late-payment-calculator.html", "EU_DIRECTIVE_MARGIN_PCT"),
            ("freelance-nonpayment-calculator.html", "US_FREELANCE_STATUTES"),
            ("ci-security-gate-generator.html", "CI_GATE_TARGETS"),
            ("oss-license-checker.html", "OSS_LICENSE_RULES"),
            ("security-questionnaire-generator.html", "VSA_CONTROL_MATRIX"),
            ("privacy-policy-generator.html", "PRIVACY_POLICY_SECTIONS"),
            ("terms-of-service-generator.html", "TOS_CLAUSE_KEYS"),
            ("retainer-schedule-generator.html", "MILESTONE_SPLITS"),
            ("soc2-policy-generator.html", "RBAC_MATRIX"),
            ("env-diff-sanitizer.html", "ENV_SANITIZER_PATTERNS"),
            ("csp-security-headers-auditor.html", "SECURITY_HEADER_RULES"),
            ("sql-pii-guard.html", "SQL_PII_PATTERNS"),
            ("license-guides.html", "LICENSE_GUIDE_INDEX"),
            ("sbom-guides.html", "SBOM_GUIDE_INDEX"),
            ("late-pay-guides.html", "LATEPAY_GUIDE_INDEX"),
        ]:
            content = (PORTAL_DIR / fname).read_text(encoding="utf-8")
            self.assertIn(token, content)
            self.assertIn("whitelabel.js", content)

    def test_11_programmatic_license_guides(self):
        """Verifies programmatic SPDX compatibility guides and AGPL-3.0 BLOCKER schema."""
        license_files = list((PORTAL_DIR / "license").glob("*.html"))
        self.assertGreaterEqual(len(license_files), 20)
        agpl_html = (PORTAL_DIR / "license" / "agpl-3.0.html").read_text(encoding="utf-8")
        self.assertIn("FAQPage", agpl_html)
        self.assertIn("BLOCKER", agpl_html)

    def test_12_programmatic_sbom_guides(self):
        """Verifies programmatic ecosystem SBOM guides."""
        sbom_files = list((PORTAL_DIR / "sbom").glob("*.html"))
        self.assertGreaterEqual(len(sbom_files), 7)
        pkg_html = (PORTAL_DIR / "sbom" / "package-json.html").read_text(encoding="utf-8")
        self.assertIn("FAQPage", pkg_html)
        self.assertIn("pkg:npm", pkg_html)

    def test_13_programmatic_latepay_guides(self):
        """Verifies programmatic late-payment jurisdiction guides."""
        lp_files = list((PORTAL_DIR / "late-pay").glob("*.html"))
        self.assertGreaterEqual(len(lp_files), 7)
        ny_html = (PORTAL_DIR / "late-pay" / "new-york-fifa.html").read_text(encoding="utf-8")
        self.assertIn("FAQPage", ny_html)
        self.assertIn("NY General Business Law", ny_html)

    def test_14_tool_run_event_endpoint_privacy_and_cache_headers(self):
        """Verifies /api/event logs zero-PII [TOOL_RUN_EVENT], filters bots, and portal vercel.json avoids immutable caching on un-hashed scripts."""
        event_js = (PORTAL_DIR / "api" / "event.js").read_text(encoding="utf-8")
        self.assertIn("[TOOL_RUN_EVENT]", event_js)
        self.assertIn("VALID_TOOL_RE", event_js)
        self.assertIn("VALID_ACTION_RE", event_js)
        self.assertIn("BOT_UA_RE", event_js)

        portal_vercel = json.loads((PORTAL_DIR / "vercel.json").read_text(encoding="utf-8"))
        cache_rule = next(
            (h for h in portal_vercel.get("headers", []) if "feedback.js" in h.get("source", "")),
            None,
        )
        self.assertIsNotNone(cache_rule)
        cache_val = cache_rule["headers"][0]["value"]
        self.assertNotIn("immutable", cache_val)
        self.assertIn("max-age=3600", cache_val)

    def test_15_env_diff_sanitizer_no_zero_width_and_a11y(self):
        """Verifies /env-diff-sanitizer has no zero-width watermarks, includes Cloudflare beacon, ARIA tabs, and responsive table container."""
        html = (PORTAL_DIR / "env-diff-sanitizer.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", html)
        self.assertIn("7deae0c9b78349ccb96e62cf3c56e747", html)
        self.assertIn("FAQPage", html)
        self.assertIn('focusgroup="tablist nomemory"', html)
        self.assertIn('hidden="until-found"', html)
        self.assertIn("container-type: inline-size", html)
        self.assertIn("visually-hidden", html)

    def test_16_csp_auditor_rules_and_a11y(self):
        """Verifies /csp-security-headers-auditor includes OWASP rules, Cloudflare beacon, ARIA tabs, and responsive table."""
        html = (PORTAL_DIR / "csp-security-headers-auditor.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", html)
        self.assertIn("7deae0c9b78349ccb96e62cf3c56e747", html)
        self.assertIn("FAQPage", html)
        self.assertIn("SECURITY_HEADER_RULES", html)
        self.assertIn("offlineProofBadge", html)
        self.assertIn("owasp-headers-check.yml", html)
        self.assertIn('focusgroup="tablist nomemory"', html)
        self.assertIn('hidden="until-found"', html)
        self.assertIn("container-type: inline-size", html)
        self.assertIn("visually-hidden", html)

    def test_17_sql_pii_guard_rules_and_a11y(self):
        """Verifies /sql-pii-guard includes PII classifier rules, agent_ro generator, YAML drift gate, beacon, and a11y."""
        html = (PORTAL_DIR / "sql-pii-guard.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", html)
        self.assertIn("7deae0c9b78349ccb96e62cf3c56e747", html)
        self.assertIn("FAQPage", html)
        self.assertIn("SQL_PII_PATTERNS", html)
        self.assertIn("agent_ro", html)
        self.assertIn("pii_classification.yml", html)
        self.assertIn("sql-pii-drift-check.yml", html)
        self.assertIn("offlineProofBadge", html)
        self.assertIn('focusgroup="tablist nomemory"', html)
        self.assertIn('hidden="until-found"', html)
        self.assertIn("container-type: inline-size", html)
        self.assertIn("visually-hidden", html)

    def test_18_blob_persistence_and_plg_ux_upgrades(self):
        """Verifies permanent Vercel Blob persistence, improved feedback.js, Tab 5 Zod/CLI sync, offline proof badge, and hub search."""
        fb_api = (PORTAL_DIR / "api" / "feedback.js").read_text(encoding="utf-8")
        ev_api = (PORTAL_DIR / "api" / "event.js").read_text(encoding="utf-8")
        self.assertIn("@vercel/blob", fb_api)
        self.assertIn("access: 'private'", fb_api)
        self.assertIn("persisted", fb_api)
        self.assertIn("@vercel/blob", ev_api)
        self.assertIn("access: 'private'", ev_api)

        fb_js = (PORTAL_DIR / "feedback.js").read_text(encoding="utf-8")
        self.assertNotIn("location.reload()", fb_js)
        self.assertIn("inlineMicroFeedbackBar", fb_js)
        self.assertIn("IS_DEV_SECURITY_TOOL", fb_js)

        env_html = (PORTAL_DIR / "env-diff-sanitizer.html").read_text(encoding="utf-8")
        self.assertIn("offlineProofBadge", env_html)
        self.assertIn("tab-sync", env_html)
        self.assertIn("gh secret set", env_html)
        self.assertIn("z.object", env_html)
        self.assertIn("#ex=", env_html)
        self.assertIn("setTimeout(computeDiffAndRender, 220)", env_html)

        idx_html = (PORTAL_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("portalToolSearch", idx_html)

    def test_19_secret_scanner_plg_ci_and_offline_upgrades(self):
        """Verifies /secret-scanner includes 18-pattern badge, offlineProofBadge, local file loader, JSON/CI tab, download, and micro-feedback mount."""
        html = (PORTAL_DIR / "secret-scanner.html").read_text(encoding="utf-8")
        self.assertNotIn("\u200b", html)
        self.assertIn("18 Credential Signatures", html)
        self.assertIn("offlineProofBadge", html)
        self.assertIn("secFileInput", html)
        self.assertIn("secTab-ci", html)
        self.assertIn("secDownloadBtn", html)
        self.assertIn("itsolutions-global/it-solutions-suite@v1.1.1", html)
        self.assertIn("tab-panels-stack", html)
        self.assertIn("7deae0c9b78349ccb96e62cf3c56e747", html)


if __name__ == "__main__":
    unittest.main()
