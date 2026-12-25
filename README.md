# IT Solutions Global Corporate Triad
### Autonomous Executive Life OS, Code Security & Speech Perception Engine
*Engineered in 100% Pure Python Standard Library • Zero External Dependencies • 100% Local-First Privacy*

---

[![PyPI Version](https://img.shields.io/pypi/v/it-solutions-suite?style=for-the-badge&logo=pypi&logoColor=white)](https://pypi.org/project/it-solutions-suite/)
[![PyPI Downloads](https://img.shields.io/pypi/dm/it-solutions-suite?style=for-the-badge&logo=pypi&logoColor=white)](https://pypi.org/project/it-solutions-suite/)
[![GitHub Release](https://img.shields.io/badge/Release-v1.1.1-3b82f6?style=for-the-badge&logo=github&logoColor=white)](https://github.com/itsolutions-global/it-solutions-suite/releases)
[![License MIT](https://img.shields.io/badge/License-MIT-amber?style=for-the-badge)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20(Pure%20Python%20stdlib)-8b5cf6?style=for-the-badge&logo=python&logoColor=white)](https://github.com/itsolutions-global/it-solutions-suite)
[![Python Version](https://img.shields.io/badge/Python-3.8%2B-38bdf8?style=for-the-badge&logo=python&logoColor=white)](https://github.com/itsolutions-global/it-solutions-suite)
[![Tests Passing](https://img.shields.io/badge/Tests-242%20Passing-22c55e?style=for-the-badge&logo=checkmarx&logoColor=white)](https://github.com/itsolutions-global/it-solutions-suite)
[![Security Audited](https://img.shields.io/badge/Security-Audited%20%26%20Zero--Leak-00f2fe?style=for-the-badge&logo=shield&logoColor=white)](https://github.com/itsolutions-global/it-solutions-suite)

---

**Zero-upload browser security & legal tools + zero-dependency Python 3 stdlib CLI (`pip install it-solutions-suite`).** Inspect `.env` secrets, HTTP CSP headers, CycloneDX SBOMs, SARIF 2.1.0 security scans, and contracts locally—with zero account walls and zero server uploads.

> **Web Studio:** [https://itsolutions-global.vercel.app](https://itsolutions-global.vercel.app) • **HF Mirror:** [https://itsolutions-global-it-solutions-suite.static.hf.space](https://itsolutions-global-it-solutions-suite.static.hf.space)

### Instant Zero-Upload Browser Tools (Try in 5 Seconds)

| Tool | What It Solves Locally (Disconnect Wi-Fi to Verify) | Direct Link |
| :--- | :--- | :--- |
| **⚡ .env Diff & Secret Sanitizer** | Compare `.env.local` vs `.env.production`, flag 18 leaked secret types via Shannon entropy, export masked `.env.example`, **Zod `env.schema.ts`**, and **`gh secret set` / `vercel env add`** CI sync scripts (live offline-verified badge) | [Open .env Diff Sanitizer](https://itsolutions-global.vercel.app/env-diff-sanitizer) |
| **🛡️ Postgres PII Guard (AI Agent Allowlists)** | Classify `pg_dump --schema-only` columns locally into `SECRET`/`PII-HIGH`/`PII-LOW`/`SAFE`, generate read-only `agent_ro` allowlist views for Claude Code / MCP, plus **`pii_classification.yml`** & **GitHub Actions drift gate** | [Open Postgres PII Guard](https://itsolutions-global.vercel.app/sql-pii-guard) |
| **🔒 Secret & Log Sanitizer** | Scan `.env`/JSON/YAML/logs locally (or load files in RAM) with **18 credential signatures + Shannon entropy**, line numbers, 1-click redacted download, and **Tab 3 JSON / GitHub Actions SARIF CI gate** | [Open Secret Scanner](https://itsolutions-global.vercel.app/secret-scanner) |
| **🧱 HTTP Headers & CSP Auditor** | Audit `curl -I`, `vercel.json`, or Nginx headers against OWASP Secure Headers, export hardened configs, and copy **Tab 5 GitHub Actions CI header gate** (`owasp-headers-check.yml`) | [Open CSP Auditor](https://itsolutions-global.vercel.app/csp-security-headers-auditor) |
| **⚖️ Contract & NDA Risk Scanner** | Flag uncapped liability, IP grabs, auto-renewal, unilateral pricing, and forced arbitration clauses with copyable redlines | [Open Contract Scanner](https://itsolutions-global.vercel.app/contract-scanner) |
| **📦 CycloneDX SBOM & License Gate** | Convert `package.json`, `requirements.txt`, `pyproject.toml`, `go.mod`, or `Cargo.toml` to CycloneDX v1.5 JSON + flag AGPL/GPL risks | [Open SBOM Studio](https://itsolutions-global.vercel.app/sbom-generator) |

---

## Use in CI / pre-commit

**GitHub Actions (with optional SARIF upload to GitHub Code Scanning):**
```yaml
- uses: actions/checkout@v4
- uses: itsolutions-global/it-solutions-suite@v1.1.1
  if: always()
  with:
    path: '.'
    fail-under: '80'
    check-licenses: 'true'
    sarif-file: 'nexusshield.sarif'
- uses: github/codeql-action/upload-sarif@v3
  if: always()
  with:
    sarif_file: 'nexusshield.sarif'
```

**pre-commit (`.pre-commit-config.yaml`):**
```yaml
repos:
  - repo: https://github.com/itsolutions-global/it-solutions-suite
    rev: v1.1.1
    hooks:
      - id: nexusshield-secrets
```

---

## 🌐 Zero-Install Web Tools (Browser Studio)
*Instant in-browser productivity. 100% Client-Side. No account required. Zero cloud uploads.*

| Web Tool | Purpose & Capabilities | Direct Live Access |
| :--- | :--- | :--- |
| **⚖️ ClaimForge** | **Statutory Late-Payment & Overdue Invoice Recovery**: Calculates India MSME Sec 16 compound interest & Sec 43B(h) corporate tax disallowance penalties, UK Late Payment Act 1998 (£40/£70/£100), EU Directive 2011/7/EU (€40), and US 2x Double Damages + CFO Demand Dossiers. | [Launch ClaimForge](https://itsolutions-global.vercel.app/payment-recovery) |
| **🏛️ ComplianceForge** | **Enterprise Security, GDPR Art. 28, SOC 2 & EU AI Act Dossier**: Generates 5-part Enterprise Procurement Dossiers including GDPR Art. 28 DPA, EU AI Act (2024/1689) Attestation, NIST SP 800-61 Incident Plan, CISO SIG-Lite Matrix & CycloneDX v1.5 SBOMs. | [Launch ComplianceForge](https://itsolutions-global.vercel.app/compliance-dossier) |
| **📐 ScopeShield** | **Out-of-Scope Change-Order Pricer & IP Escrow Gatekeeper**: Converts informal client scope creep into priced Bilateral Change Orders (SOW-CO) and Conditional Intellectual Property Handover Certificates. | [Launch ScopeShield](https://itsolutions-global.vercel.app/scope-shield) |
| **🛡️ ClauseGuard** | **Contract, NDA & MSA Audit**: Instant local scanner detecting uncapped liability, non-competes, IP assignment overreach, and multi-jurisdiction clauses (US / UK UCTA 1977 / EU GDPR & AI Act / Indian Contract Act § 27/28). | [Launch ClauseGuard](https://itsolutions-global.vercel.app/contract-scanner) |
| **📄 DocuPulse** | **Invoice & Receipt to CSV/TSV**: In-browser OCR & structured table extractor with line-item math reconciliation, subtotal/tax auditing, and RFC 4180 export. | [Launch DocuPulse](https://itsolutions-global.vercel.app/invoice-extractor) |
| **🎙️ EchoStream** | **Meeting Copilot & Calendar Action Sync**: Audio transcript triage with VoiceGuard PII/secret scrubbing and 1-click RFC 5545 iCalendar (`.ics`) action items sync. | [Launch EchoStream](https://itsolutions-global.vercel.app/meeting-followup) |
| **📦 CycloneDX SBOM & OSS License Checker** | **Client-Side SBOM & Copyleft Risk Audit**: Convert `package.json`, `requirements.txt`, `pyproject.toml`, `go.mod`, or `Cargo.toml` into CycloneDX v1.5 JSON SBOMs and flag AGPL/SSPL/GPL copyleft blockers + export `THIRD_PARTY_LICENSES.txt`. | [SBOM Studio](https://itsolutions-global.vercel.app/sbom-generator) • [OSS License Checker](https://itsolutions-global.vercel.app/oss-license-checker) |
| **🔒 Secret Sanitizer, Postgres PII Guard & CI/CD Gates** | **Browser DevSecOps Suite**: 18-rule + Shannon entropy secret scanner (local file loader + JSON/SARIF tab), `.env` Diff + Zod `env.schema.ts` + CLI sync, Postgres PII Guard (`agent_ro` allowlist views + CI drift gate), OWASP CSP headers auditor (+ CI gate), and ready-to-commit GitHub Actions workflows. | [Secret Scanner](https://itsolutions-global.vercel.app/secret-scanner) • [.env Diff](https://itsolutions-global.vercel.app/env-diff-sanitizer) • [SQL PII Guard](https://itsolutions-global.vercel.app/sql-pii-guard) • [CSP Auditor](https://itsolutions-global.vercel.app/csp-security-headers-auditor) • [CI/CD Gate](https://itsolutions-global.vercel.app/ci-security-gate-generator) |
| **🛡️ GDPR DPA, EU AI Act & NIST IRP** | **Compliance Generators**: Generate GDPR Art. 28 DPAs, EU AI Act Art. 50 risk classifications, and SOC 2 / NIST SP 800-61 incident response playbooks locally. | [GDPR DPA](https://itsolutions-global.vercel.app/gdpr-dpa-generator) • [EU AI Act](https://itsolutions-global.vercel.app/eu-ai-act-checker) • [NIST IRP](https://itsolutions-global.vercel.app/incident-response-generator) |
| **📑 NDA, Scope Creep & Late-Pay Calculators** | **Legal & Revenue Recovery**: NDA residuals checker, Scope Creep rush pricer, MSME 43B(h), UK 1998 Act, EU 2011/7/EU, and US Freelance 2x Damages calculators. | [NDA Checker](https://itsolutions-global.vercel.app/nda-checker) • [Scope Creep](https://itsolutions-global.vercel.app/scope-creep-calculator) • [MSME](https://itsolutions-global.vercel.app/msme-43bh-calculator) • [UK](https://itsolutions-global.vercel.app/uk-late-payment-calculator) • [EU](https://itsolutions-global.vercel.app/eu-late-payment-calculator) • [US 2x](https://itsolutions-global.vercel.app/freelance-nonpayment-calculator) |
| **💼 Digital White-Label Desk** | **Instant Cryptographic Branding Keys (\$29 / \$49 / \$99)**: Perpetual offline-verifiable white-label license keys (`ITSG-WL-...`) for law/CA firms, agencies, and security consultancies via instant Blink checkout. | [Open Licensing Desk](https://itsolutions-global.vercel.app/solutions) |

---

## ⚡ What is the Corporate Triad?

Modern knowledge workers and engineering teams lose over **40% of their productive day** to cognitive fragmentation: context switching between disjointed apps, manual terminal drudgery, meeting note-taking anxiety, and the constant fear of accidental API key leaks.

The **Corporate Triad** unifies your daily digital workflow into a single, cohesive, local-first operating system powered entirely by Python's standard library:

```mermaid
graph TD
    subgraph Enterprise_Workstation ["The Autonomous Corporate Triad (Local-First)"]
        ES["EchoStream v1.0<br/><b>System of Perception</b><br/>• VoiceGuard Secret DLP<br/>• Drop Ingestion (data/transcripts/)<br/>• Sub-150ms Meeting Triage"]
        CP["CorePulse v1.0<br/><b>System of Action</b><br/>• Executive Glassmorphic Cockpit (:8080)<br/>• Desktop Omnibar (Ctrl+Shift+Space)<br/>• High-Throughput SQLite WAL Engine"]
        NS["NexusShield v1.0<br/><b>System of Defense</b><br/>• Shannon Entropy Scanner (H >= 4.5)<br/>• Offline CVE Dependency Auditor<br/>• Git Pre-Commit Quality Gate"]
    end

    Input["Spontaneous Thoughts & Audio"] --> Omni["Omnibar (Ctrl+Shift+Space)"]
    Input --> Drop["data/transcripts/ Drop"]
    Drop --> ES
    Omni --> CP
    ES -- "Auto-Staged Tasks" --> CP
    ES -- "Verbal Secret Redaction" --> NS
    CP -- "1-Click /scan Trigger" --> NS
    CP --> SQLite[("Local SQLite WAL Store")]
    NS --> SecurityAudit[("Local SAST & Secret Audit")]
```

1. **⚡ CorePulse v1.0 (Action)**: Desktop executive workspace cockpit, habit streak engine, local Snippet Vault & dynamic variable expander (`;;standup`), 2-way Markdown Vault export, and SQLite WAL persistence.
2. **🛡️ NexusShield v1.1 (Defense)**: High-entropy Shannon secret interceptor, Git commit history time-machine scanner (`scan-history`), CycloneDX v1.5 SBOM generator (`sbom`), OSS copyleft license compatibility auditor (`licenses`), 1-click `.env` secret remediation (`remediate`), and offline dependency CVE auditor.
3. **🎙️ EchoStream v1.0 (Perception)**: Speech transcript triage, VoiceGuard credential DLP redaction, Granola-style live scratchpad + transcript merger (`merge`), follow-up email draft generator, and cross-meeting commitment tracker (`commitments`).
4. **📄 DocuPulse v1.0 (Finance & Operations)**: Autonomous invoice, receipt & purchase order extraction engine with math discrepancy auditing, duplicate billing fraud detection, and 1-click CSV financial ledger export (`it-solutions invoice demo`).
5. **⚖️ ClauseGuard v1.0 (Legal & Contract Protection)**: 100% offline contract, NDA & MSA risk scanner that catches predatory clauses (*Uncapped Liability, Auto-Renewal Traps, Broad IP Grabs, Non-Competes, Net-90 Payment Delays*) and generates ready-to-paste redline counter-proposals (`it-solutions contract demo`).

---

## 📦 Developer Onboarding Workflow: `pip install it-solutions-suite`

For individual developers and engineering teams, the easiest way to distribute and install the entire Corporate Triad across workstations is via PyPI:

### Step 1: Install via PyPI
```bash
pip install it-solutions-suite
```
*Zero external runtime dependencies. Installs cleanly in standard Python 3.8+ virtual environments.*

### Step 2: Verify Suite Health
```bash
it-solutions health
```
Verifies local Python standard library modules, SQLite WAL support, and environment paths.

### Step 3: Launch Executive Productivity Cockpit
```bash
it-solutions pulse --port 8080
```
👉 Open your browser to: **`http://127.0.0.1:8080/`** for the dark-mode glassmorphic control center.

### Step 4: Summon Desktop Omnibar (`Ctrl+Shift+Space`)
Run the background Omnibar daemon for global 800ms thought capture from any active window:
```bash
it-solutions pulse --omnibar
```

### Step 5: Enforce Codebase Security & Git Pre-Commit Gate
Scan your repository for leaked AWS keys, OpenAI tokens, Stripe credentials, unpatched CVEs, and optionally export SARIF 2.1.0 for GitHub Code Scanning:
```bash
it-solutions shield scan . --fail-under 85 --sarif nexusshield.sarif
```

### Step 6: Activate Ambient "Drop-and-Forget" Meeting Ingestion
Start the automatic sentry watching your meeting transcripts directory:
```bash
it-solutions stream watch data/transcripts
```

---

## 🚀 Alternative: 60-Second Quickstart from Source

You can also run directly from source without `pip install`:

```bash
# 1. Clone repository
git clone https://github.com/itsolutions-global/it-solutions-suite.git
cd it-solutions-suite

# 2. Launch CorePulse
python products/cli.py pulse --port 8080

# 3. Run Security Audit
python products/cli.py shield scan . --fail-under 85

# 4. Run Meeting Ingestion Demo
python products/cli.py stream demo
```

---

## 🌟 Feature Showcase

### 1. Desktop Quick-Capture Omnibar (`Ctrl+Shift+Space`)
Summon an omnipresent floating input HUD in **<15ms** from any active window on your workstation. Capture spontaneous thoughts, strategic deliverables, or trigger security audits in under **800ms**:

```
[ Ctrl + Shift + Space ]  -->  "Deploy auth patch by 4 PM !p1 #security ~30m"
```
- **Shorthand Syntax**:
  - `!p1`, `!p2`, `!p3`, `!p4` $\rightarrow$ Priority mapping (Critical to Low).
  - `#engineering`, `#security`, `#client` $\rightarrow$ Dynamic category tags.
  - `~15m`, `~30m`, `~1h` $\rightarrow$ Automatic time duration estimates.
  - `/scan` or `!scan` $\rightarrow$ **1-Click Workspace Security Audit** without opening a terminal!

---

### 2. Ambient "Drop-and-Forget" Meeting Ingestion (`data/transcripts/`)
Never type meeting notes or action items manually again.

```
Zoom / Teams / Meet Transcript (.txt, .vtt, .json)
                       │
                       ▼
           [ data/transcripts/ ]
                       │
                       ▼  (Automatic Autonomous Ingestion)
      ┌────────────────────────────────┐
      │  VoiceGuard DLP Sanitization   │  <-- Intercepts exposed keys
      ├────────────────────────────────┤
      │  SemanticStreamParser Action   │  <-- Isolates deliverables & owners
      ├────────────────────────────────┤
      │  Direct CorePulse Task Stage   │  <-- Written to SQLite WAL Store
      └────────────────────────────────┘
```
- Drop any call transcript or voice memo into `data/transcripts/`.
- EchoStream sanitizes credentials with **VoiceGuard**, parses action items, and stages them directly into CorePulse with **zero clicks**—reclaiming **~45 minutes per call**.

---

### 3. NexusShield: Zero-Leak Code Security & SAST
Stop leaked AWS keys, OpenAI tokens, and vulnerable dependencies before they enter git history:
- **Shannon Entropy Detection**: $H(X) = -\sum P(x_i) \log_2 P(x_i) \ge 4.5$ mathematically detects arbitrary high-entropy secrets regardless of variable names.
- **Automated Safe Redaction**: Sensitive keys are masked in-memory (`sk-proj-ab...7890`).
- **Offline Dependency CVE Auditing**: Evaluates `requirements.txt` and `package.json` without leaking package manifests to external servers.
- **Git Pre-Commit Hook**: 1-line installation prevents accidental leaks:
  ```bash
  it-solutions shield scan . --fail-under 85
  ```

---

### 4. CorePulse Executive Cockpit & SQLite WAL Concurrency
- **Glassmorphic Dark-Mode Cockpit**: Responsive UI featuring live uptime heartbeat, habit flame badges, velocity metrics, and terminal execution audit logs.
- **Enterprise SQLite WAL Engine**: Employs `PRAGMA journal_mode=WAL` with sub-millisecond concurrent read/write throughput (benchmarked across 20+ simultaneous threads with 0 lock errors).
- **1-Click Workflow Automations**:
  - *Morning Focus Protocol*: Syncs calendars, compacts meeting fragmentation, mutes distractions, and spawns dev terminals (`25m saved`).
  - *Inbox Zero Triage*: Scans, classifies, auto-archives low-priority noise, and drafts VIP replies (`40m saved`).
  - *Deep Work Shield*: Engages distraction firewalls and Pomodoro acoustic soundscapes (`35m saved`).

---

## ⌨️ Universal Keyboard Cheatsheet

| Shortcut (Win / Linux) | Shortcut (macOS) | Action | Target System |
| :--- | :--- | :--- | :--- |
| **`Ctrl + Shift + Space`** | **`Cmd + Shift + Space`** | **Universal Quick-Capture Omnibar** | CorePulse / Omnibar |
| **`Ctrl + Space`** | **`Cmd + K`** | **Command Palette HUD** | CorePulse Cockpit |
| **`Alt + 1`** | **`Option + 1`** | Trigger: **Morning Focus Protocol** | CorePulse Workflows |
| **`Alt + 2`** | **`Option + 2`** | Trigger: **Inbox Zero Triage** | CorePulse Workflows |
| **`Alt + 3`** | **`Option + 3`** | Trigger: **Deep Work Distraction Shield**| CorePulse Workflows |
| **`Alt + 4`** | **`Option + 4`** | Trigger: **Weekly Velocity Audit** | CorePulse Workflows |
| **`Space`** | **`Space`** | Toggle habit completion / Increment streak | CorePulse Habits |
| **`Esc`** | **`Esc`** | Dismiss Omnibar or active modal | Global |

---

## 🧪 Comprehensive Verification & Test Suite

All **242** automated unit, integration, and browser-tool tests across 8 product suites pass with zero external dependencies:

```bash
python -m unittest discover -s products/clauseguard/tests -p "test_*.py"   # 10 tests
python -m unittest discover -s products/corepulse/tests -p "test_*.py"     # 102 tests
python -m unittest discover -s products/docupulse/tests -p "test_*.py"     # 10 tests
python -m unittest discover -s products/echostream/tests -p "test_*.py"    # 24 tests
python -m unittest discover -s products/nexusbridge/tests -p "test_*.py"   # 35 tests
python -m unittest discover -s products/nexusshield/tests -p "test_*.py"   # 25 tests
python -m unittest discover -s products/portal/tests -p "test_*.py"        # 16 tests
python -m unittest discover -s products/tests -p "test_*.py"               # 20 tests
```

---

## 📁 Repository Directory Structure

```
it-solutions/
├── products/
│   ├── cli.py               # Unified multi-product CLI harness (it-solutions)
│   ├── corepulse/           # System of Action: Executive Life OS & Habit Engine
│   │   ├── corepulse/       # REST API, SQLite WAL, Workflows, Glassmorphic UI
│   │   └── tests/           # 47 unit & concurrency tests
│   ├── nexusshield/         # System of Defense: Local SAST & Secret Interceptor
│   │   ├── nexusshield/     # Entropy engine, CVE database, Scanner, Scorer
│   │   └── tests/           # 11 unit & regression tests
│   ├── echostream/          # System of Perception: Audio Triage & VoiceGuard
│   │   ├── echostream/      # VoiceGuard DLP, Semantic Parser, Ingestion Pipeline
│   │   └── tests/           # 25 unit & drop tests
│   └── tests/               # 11 CLI integration tests
├── data/
│   ├── transcripts/         # Drop-and-forget ingestion folder
│   └── corepulse.sqlite3    # Enterprise SQLite database in WAL mode
├── company/
│   ├── growth/portal/       # Cloud showcase & 1-line turnkey installers
│   ├── growth/routines/     # Pre-built community automation playbooks
│   └── health_monitor.py    # Automated suite health & test verification
└── README.md                # Global documentation & quickstart
```

---

## 🔒 Privacy & Local-First Compute Guarantee

- **Zero CLI Telemetry**: The Python CLI (`pip install it-solutions-suite`) never opens outbound telemetry sockets or sends tracking pings.
- **Zero Input Uploads (Browser Tools)**: `.env` files, HTTP headers, invoices, and contracts stay 100% in browser memory (the web portal uses only cookieless Cloudflare Web Analytics pageview counts—never your inputs).
- **Your Data Remains Yours**: Local SQLite database files (`corepulse.sqlite3`) stay strictly on your local disk.

---

## 📄 License

This enterprise suite is licensed under the **MIT License**. Free to use, modify, and distribute for individuals, developers, and organizations.

---
*Autonomous Enterprise Architecture by IT Solutions Global Corporation*  
*Cloud Portal: [itsolutions-global.vercel.app](https://itsolutions-global.vercel.app)*
