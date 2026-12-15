"""
NexusShield Dependency Vulnerability Scanner
Cross-references manifest packages (requirements.txt, package.json) against known CVE advisories.
"""

import json
import re
from typing import Any, Dict, List, Optional, Tuple

# Local Offline Vulnerability Advisory Database
KNOWN_ADVISORIES: Dict[str, List[Dict[str, Any]]] = {
    # --- Python Ecosystem ---
    "requests": [
        {
            "cve": "CVE-2023-32681",
            "title": "Proxy-Authorization Header Leak",
            "vulnerable_below": "2.31.0",
            "safe_version": "2.31.0",
            "severity": "High",
            "cvss": 7.5,
            "description": "Requests leaks Proxy-Authorization headers to destination servers when following redirects."
        }
    ],
    "urllib3": [
        {
            "cve": "CVE-2023-45803",
            "title": "HTTP Request Smuggling & Header Stripping",
            "vulnerable_below": "1.26.18",
            "safe_version": "1.26.18",
            "severity": "High",
            "cvss": 7.8,
            "description": "urllib3 fails to strip Cookie headers when redirected across origins."
        }
    ],
    "cryptography": [
        {
            "cve": "CVE-2023-49083",
            "title": "NULL Pointer Dereference in PKCS12 Certificate Loading",
            "vulnerable_below": "41.0.6",
            "safe_version": "41.0.6",
            "severity": "Medium",
            "cvss": 5.3,
            "description": "Calling load_pkcs12 with certificates without a private key causes a segmentation fault."
        }
    ],
    "flask": [
        {
            "cve": "CVE-2023-30861",
            "title": "Session Cookie Secret Key Disclosure",
            "vulnerable_below": "2.2.5",
            "safe_version": "2.2.5",
            "severity": "High",
            "cvss": 7.5,
            "description": "Flask session cookies exposed to unintended caching layers."
        }
    ],
    "django": [
        {
            "cve": "CVE-2024-27351",
            "title": "Regular Expression Denial of Service in URL Validator",
            "vulnerable_below": "4.2.11",
            "safe_version": "4.2.11",
            "severity": "High",
            "cvss": 7.5,
            "description": "Django regular expression denial of service in django.core.validators.URLValidator."
        }
    ],
    "jinja2": [
        {
            "cve": "CVE-2024-22195",
            "title": "Cross-Site Scripting via xmlattr Filter",
            "vulnerable_below": "3.1.3",
            "safe_version": "3.1.3",
            "severity": "Medium",
            "cvss": 6.1,
            "description": "Jinja xmlattr filter allows injection of arbitrary HTML/JS attributes."
        }
    ],
    "pillow": [
        {
            "cve": "CVE-2024-28219",
            "title": "Buffer Overflow in ImageColor Parsing",
            "vulnerable_below": "10.2.0",
            "safe_version": "10.2.0",
            "severity": "Critical",
            "cvss": 9.8,
            "description": "Heap buffer overflow in Pillow ImageColor.getrgb allowing arbitrary code execution."
        }
    ],
    "aiohttp": [
        {
            "cve": "CVE-2024-23334",
            "title": "Static File Path Traversal",
            "vulnerable_below": "3.9.2",
            "safe_version": "3.9.2",
            "severity": "High",
            "cvss": 7.5,
            "description": "aiohttp directory traversal via static route handlers with follow_symlinks=True."
        }
    ],
    "pyyaml": [
        {
            "cve": "CVE-2020-14343",
            "title": "Arbitrary Code Execution via Default YAML Loader",
            "vulnerable_below": "5.4.0",
            "safe_version": "5.4.0",
            "severity": "Critical",
            "cvss": 9.8,
            "description": "PyYAML untrusted YAML loading allows arbitrary code execution via FullLoader."
        }
    ],
    "werkzeug": [
        {
            "cve": "CVE-2024-34069",
            "title": "Debugger Console Remote Code Execution",
            "vulnerable_below": "3.0.3",
            "safe_version": "3.0.3",
            "severity": "High",
            "cvss": 7.5,
            "description": "Interactive developer debugger pin bypass leading to unauthorized command execution."
        }
    ],
    "fastapi": [
        {
            "cve": "CVE-2024-24762",
            "title": "Content-Type Header Regular Expression Denial of Service",
            "vulnerable_below": "0.109.1",
            "safe_version": "0.109.1",
            "severity": "High",
            "cvss": 7.5,
            "description": "FastAPI/Starlette multipart header parsing ReDoS allows unauthenticated CPU exhaustion."
        }
    ],
    "starlette": [
        {
            "cve": "CVE-2024-47874",
            "title": "Multipart Form Memory Exhaustion Denial of Service",
            "vulnerable_below": "0.40.0",
            "safe_version": "0.40.0",
            "severity": "High",
            "cvss": 7.5,
            "description": "Starlette treats multipart form-data parts without a filename as unlimited in memory, enabling DoS."
        }
    ],

    # --- JavaScript / Node Ecosystem ---
    "lodash": [
        {
            "cve": "CVE-2020-8203",
            "title": "Prototype Pollution via zipObjectDeep",
            "vulnerable_below": "4.17.21",
            "safe_version": "4.17.21",
            "severity": "High",
            "cvss": 7.4,
            "description": "Prototype pollution in lodash via zipObjectDeep allows property injection."
        }
    ],
    "jsonwebtoken": [
        {
            "cve": "CVE-2022-23529",
            "title": "Insecure Key Object Verification RCE",
            "vulnerable_below": "9.0.0",
            "safe_version": "9.0.0",
            "severity": "High",
            "cvss": 7.6,
            "description": "jsonwebtoken library allows arbitrary file write or RCE through malicious key object."
        }
    ],
    "axios": [
        {
            "cve": "CVE-2021-3749",
            "title": "Regular Expression Denial of Service in trim",
            "vulnerable_below": "0.21.4",
            "safe_version": "0.21.4",
            "severity": "High",
            "cvss": 7.5,
            "description": "Axios ReDoS via data trimming on specific unauthenticated HTTP inputs."
        }
    ],
    "minimatch": [
        {
            "cve": "CVE-2022-3517",
            "title": "ReDoS via Regular Expression Glob Parsing",
            "vulnerable_below": "3.0.5",
            "safe_version": "3.0.5",
            "severity": "Medium",
            "cvss": 6.2,
            "description": "Denial of Service via complex regular expression wildcard matches."
        }
    ],
    "express": [
        {
            "cve": "CVE-2024-29041",
            "title": "Open Redirect via Malformed Request URL",
            "vulnerable_below": "4.19.2",
            "safe_version": "4.19.2",
            "severity": "Medium",
            "cvss": 6.1,
            "description": "Express open redirect vulnerability handling malformed relative path headers."
        }
    ],
    "next": [
        {
            "cve": "CVE-2024-34351",
            "title": "Server-Side Request Forgery (SSRF) in Server Actions",
            "vulnerable_below": "14.1.1",
            "safe_version": "14.1.1",
            "severity": "High",
            "cvss": 7.5,
            "description": "Next.js Server Actions Host header SSRF allows internal network probing."
        }
    ],
    "semver": [
        {
            "cve": "CVE-2022-25883",
            "title": "ReDoS in SemVer Range Validator",
            "vulnerable_below": "7.5.2",
            "safe_version": "7.5.2",
            "severity": "High",
            "cvss": 7.5,
            "description": "semver ReDoS when comparing very long untrusted range inputs."
        }
    ],
    "vite": [
        {
            "cve": "CVE-2025-30208",
            "title": "Arbitrary File Read Bypass via @fs Query",
            "vulnerable_below": "6.2.3",
            "safe_version": "6.2.3",
            "severity": "High",
            "cvss": 7.5,
            "description": "Vite dev server allows reading arbitrary files outside serving allowlist via crafted query parameters."
        }
    ],

    # --- Go Ecosystem ---
    "golang.org/x/net": [
        {
            "cve": "CVE-2023-44487",
            "title": "HTTP/2 Rapid Reset Stream Cancellation DoS",
            "vulnerable_below": "0.17.0",
            "safe_version": "0.17.0",
            "severity": "High",
            "cvss": 7.5,
            "description": "Unbounded HTTP/2 stream resets allow denial-of-service against Go HTTP servers."
        }
    ],
    "golang.org/x/crypto": [
        {
            "cve": "CVE-2024-45337",
            "title": "SSH PublicKeyCallback Authorization Misuse",
            "vulnerable_below": "0.31.0",
            "safe_version": "0.31.0",
            "severity": "Critical",
            "cvss": 9.1,
            "description": "Misuse of ServerConfig.PublicKeyCallback can allow authorization bypass during SSH handshakes."
        }
    ]
}


def parse_version_tuple(version_str: str) -> Tuple[int, ...]:
    """Converts a semantic version string (e.g., '2.31.0') into an integer comparison tuple."""
    # Strip any prefix like ^, ~, >=, ==, v
    cleaned = re.sub(r"^[^\d]*", "", version_str).strip()
    parts = []
    for piece in cleaned.split("."):
        # Match only digits from leading piece
        m = re.match(r"^\d+", piece)
        if m:
            parts.append(int(m.group(0)))
        else:
            parts.append(0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts)


def is_version_vulnerable(current_version: str, vulnerable_below: str) -> bool:
    """Returns True if current_version < vulnerable_below."""
    try:
        curr_tuple = parse_version_tuple(current_version)
        vuln_tuple = parse_version_tuple(vulnerable_below)
        return curr_tuple < vuln_tuple
    except Exception:
        return False


class DependencyScanner:
    """Zero-dependency manifest vulnerability scanner."""

    def __init__(self, advisories: Optional[Dict[str, List[Dict[str, Any]]]] = None):
        self.advisories = advisories or KNOWN_ADVISORIES

    def parse_requirements_txt(self, content: str) -> List[Tuple[str, str, int]]:
        """Parses requirements.txt content into (package_name, version, line_number)."""
        packages = []
        for line_idx, line in enumerate(content.splitlines(), start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # Handle pkg==1.2.3, pkg>=1.2.3, pkg<=1.2.3
            match = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*(?:==|>=|<=|~=)\s*([0-9a-zA-Z\.\-]+)", line)
            if match:
                pkg_name = match.group(1).lower().replace("_", "-")
                version = match.group(2)
                packages.append((pkg_name, version, line_idx))
            else:
                # Handle bare package name without version (warn or skip)
                bare = re.match(r"^([a-zA-Z0-9_\-\.]+)", line)
                if bare:
                    pkg_name = bare.group(1).lower().replace("_", "-")
                    packages.append((pkg_name, "0.0.0", line_idx))
        return packages

    def parse_package_json(self, content: str) -> List[Tuple[str, str, int]]:
        """Parses package.json dependencies and devDependencies with 1-based line numbers."""
        packages = []
        try:
            data = json.loads(content)
        except Exception:
            return packages

        lines = content.splitlines()
        deps = {}
        if isinstance(data.get("dependencies"), dict):
            deps.update(data["dependencies"])
        if isinstance(data.get("devDependencies"), dict):
            deps.update(data["devDependencies"])

        for pkg, raw_ver in deps.items():
            clean_ver = re.sub(r"[\^~>=<v]", "", str(raw_ver)).strip()
            line_num = 1
            needle = f'"{pkg}"'
            for idx, ln in enumerate(lines, start=1):
                if needle in ln:
                    line_num = idx
                    break
            packages.append((pkg.lower(), clean_ver, line_num))

        return packages

    def parse_pyproject_toml(self, content: str) -> List[Tuple[str, str, int]]:
        """Parses PEP 621 dependencies and [tool.poetry.dependencies] from pyproject.toml."""
        packages: List[Tuple[str, str, int]] = []
        in_pep621_deps = False
        in_poetry_deps = False

        for line_idx, raw_line in enumerate(content.splitlines(), start=1):
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            section = re.match(r"^\[([^\]]+)\]", stripped)
            if section:
                sec_name = section.group(1).strip().lower()
                in_poetry_deps = sec_name == "tool.poetry.dependencies"
                in_pep621_deps = False
                continue

            if re.match(r"^dependencies\s*=\s*\[", stripped) and not in_poetry_deps:
                in_pep621_deps = True
                # Handle single-line dependencies = ["requests==2.20.0"]
                if "]" in stripped:
                    for item in re.findall(r"['\"]([^'\"]+)['\"]", stripped):
                        m = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*(?:==|>=|<=|~=)\s*([0-9a-zA-Z\.\-]+)", item.strip())
                        if m:
                            packages.append((m.group(1).lower().replace("_", "-"), m.group(2), line_idx))
                    in_pep621_deps = False
                continue

            if in_pep621_deps:
                for item in re.findall(r"['\"]([^'\"]+)['\"]", stripped):
                    m = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*(?:==|>=|<=|~=)\s*([0-9a-zA-Z\.\-]+)", item.strip())
                    if m:
                        packages.append((m.group(1).lower().replace("_", "-"), m.group(2), line_idx))
                if "]" in stripped:
                    in_pep621_deps = False
                continue

            if in_poetry_deps:
                m = re.match(r'^([a-zA-Z0-9_\-\.]+)\s*=\s*["\'][\^~>=<]*([0-9a-zA-Z\.\-]+)', stripped)
                if not m:
                    m = re.match(r'^([a-zA-Z0-9_\-\.]+)\s*=\s*\{[^}]*version\s*=\s*["\'][\^~>=<]*([0-9a-zA-Z\.\-]+)', stripped)
                if m and m.group(1).lower() != "python":
                    packages.append((m.group(1).lower().replace("_", "-"), m.group(2), line_idx))

        return packages

    def parse_go_mod(self, content: str) -> List[Tuple[str, str, int]]:
        """Parses single-line and multiline require blocks from go.mod."""
        packages: List[Tuple[str, str, int]] = []
        in_require_block = False

        for line_idx, raw_line in enumerate(content.splitlines(), start=1):
            clean = raw_line.split("//", 1)[0].strip()
            if not clean:
                continue
            if re.match(r"^require\s*\($", clean):
                in_require_block = True
                continue
            if in_require_block:
                if clean == ")":
                    in_require_block = False
                    continue
                m = re.match(r"^([^\s]+)\s+v([0-9a-zA-Z\.\-]+)", clean)
                if m:
                    packages.append((m.group(1).lower(), m.group(2), line_idx))
            else:
                m = re.match(r"^require\s+([^\s]+)\s+v([0-9a-zA-Z\.\-]+)", clean)
                if m:
                    packages.append((m.group(1).lower(), m.group(2), line_idx))

        return packages

    def scan_manifest(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Scans a manifest file for packages matching CVE advisories."""
        findings = []
        filename = file_path.lower().replace("\\", "/").split("/")[-1]

        if "requirements" in filename or filename.endswith(".txt"):
            parsed_pkgs = self.parse_requirements_txt(content)
            ecosystem = "pypi"
        elif "pyproject.toml" in filename:
            parsed_pkgs = self.parse_pyproject_toml(content)
            ecosystem = "pypi"
        elif "package.json" in filename:
            parsed_pkgs = self.parse_package_json(content)
            ecosystem = "npm"
        elif filename == "go.mod":
            parsed_pkgs = self.parse_go_mod(content)
            ecosystem = "golang"
        else:
            return []

        for pkg_name, version, line_num in parsed_pkgs:
            # Check if package is in advisory database
            if pkg_name in self.advisories:
                for adv in self.advisories[pkg_name]:
                    if is_version_vulnerable(version, adv["vulnerable_below"]):
                        findings.append({
                            "id": adv["cve"],
                            "title": f"Vulnerable Dependency: {pkg_name} {version} ({adv['cve']})",
                            "package": pkg_name,
                            "installed_version": version,
                            "safe_version": adv["safe_version"],
                            "severity": adv["severity"],
                            "cvss": adv["cvss"],
                            "category": "Known Dependency CVE",
                            "type": "cve_vulnerability",
                            "ecosystem": ecosystem,
                            "file": file_path,
                            "line": line_num,
                            "description": adv["description"],
                            "remediation": f"Upgrade {pkg_name} to >={adv['safe_version']} in {filename}."
                        })

        return findings
