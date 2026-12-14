"""
NexusShield SARIF 2.1.0 Exporter
Converts local NexusShield audit findings into SARIF 2.1.0 JSON for GitHub Code Scanning.
Zero external dependencies; strictly preserves redacted secret previews (never raw secrets).
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from nexusshield import __product__, __version__

SARIF_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"

_SEVERITY_TO_SARIF_LEVEL: Dict[str, str] = {
    "Critical": "error",
    "High": "error",
    "Medium": "warning",
    "Low": "note",
}

_SEVERITY_TO_SCORE: Dict[str, str] = {
    "Critical": "9.0",
    "High": "7.5",
    "Medium": "5.0",
    "Low": "2.5",
}


def _normalize_uri(file_path: str, base_dir: Optional[Union[str, Path]] = None) -> str:
    """Returns a forward-slash POSIX URI relative to base_dir when possible."""
    raw = str(file_path or "").strip()
    if not raw:
        return "unknown"
    if base_dir is not None:
        try:
            rel = Path(raw).resolve().relative_to(Path(base_dir).resolve())
            return rel.as_posix()
        except Exception:
            pass
    return raw.replace("\\", "/").lstrip("./") or "unknown"


def to_sarif(result: Dict[str, Any], base_dir: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Converts a NexusShield scan result dictionary into a SARIF 2.1.0 log dictionary."""
    findings: List[Dict[str, Any]] = result.get("findings", []) or []
    rules_by_id: Dict[str, Dict[str, Any]] = {}
    sarif_results: List[Dict[str, Any]] = []

    for finding in findings:
        rule_id = str(finding.get("id") or "NEXUSSHIELD-FINDING").strip()
        title = str(finding.get("title") or rule_id)
        severity = str(finding.get("severity") or "Medium")
        category = str(finding.get("category") or "Security")
        description = str(finding.get("description") or title)
        remediation = str(finding.get("remediation") or "Remediate finding before merging.")

        if rule_id not in rules_by_id:
            rules_by_id[rule_id] = {
                "id": rule_id,
                "name": title,
                "shortDescription": {"text": title},
                "fullDescription": {"text": description},
                "help": {"text": remediation},
                "properties": {
                    "security-severity": _SEVERITY_TO_SCORE.get(severity, "5.0"),
                    "tags": ["security", category.lower().replace(" ", "-")],
                },
            }

        level = _SEVERITY_TO_SARIF_LEVEL.get(severity, "warning")
        uri = _normalize_uri(finding.get("file", ""), base_dir=base_dir)
        try:
            start_line = max(1, int(finding.get("line") or 1))
        except (TypeError, ValueError):
            start_line = 1

        msg_parts = [f"{title}: {description}"]
        if finding.get("redacted_secret"):
            msg_parts.append(f"Preview: {finding['redacted_secret']}")
        elif finding.get("installed_version") and finding.get("safe_version"):
            msg_parts.append(
                f"Installed {finding['installed_version']} -> Safe >={finding['safe_version']}"
            )
        if remediation:
            msg_parts.append(f"Action: {remediation}")

        sarif_results.append({
            "ruleId": rule_id,
            "level": level,
            "message": {"text": " | ".join(msg_parts)},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {
                            "uri": uri,
                            "uriBaseId": "%SRCROOT%",
                        },
                        "region": {"startLine": start_line},
                    }
                }
            ],
        })

    return {
        "$schema": SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": __product__,
                        "informationUri": "https://github.com/itsolutions-global/it-solutions-suite",
                        "version": __version__,
                        "rules": list(rules_by_id.values()),
                    }
                },
                "results": sarif_results,
            }
        ],
    }
