"""Utilities for sharing SonarQube findings with other agents."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Optional

from .parser import SonarQubeFinding, SonarQubeMetrics


def export_for_agents(
    findings: List[SonarQubeFinding],
    metrics: SonarQubeMetrics,
    output_path: Path | str,
    csv_source: str,
) -> None:
    """Export SonarQube findings in a format that can be consumed by other agents."""
    
    output_path = Path(output_path)
    
    # Create structured JSON export
    findings_dict = [asdict(f) for f in findings]
    metrics_dict = asdict(metrics)
    
    # Group findings for easy access
    by_file = _group_by_file(findings)
    by_severity = _group_by_severity(findings)
    by_type = _group_by_type(findings)
    
    export_data = {
        "source": "sonarqube",
        "csv_source": csv_source,
        "generated_at": get_current_timestamp(),
        "findings": findings_dict,
        "metrics": metrics_dict,
        "by_file": by_file,
        "by_severity": by_severity,
        "by_type": by_type,
    }
    
    output_path.write_text(json.dumps(export_data, indent=2), encoding="utf-8")


def get_findings_for_file(
    findings_json_path: Path | str,
    file_path: str,
) -> List[Dict]:
    """Get SonarQube findings for a specific file."""
    
    findings_json_path = Path(findings_json_path)
    if not findings_json_path.exists():
        return []
    
    data = json.loads(findings_json_path.read_text(encoding="utf-8"))
    
    # Match file path
    by_file = data.get("by_file", {})
    return by_file.get(file_path, [])


def get_findings_by_severity(
    findings_json_path: Path | str,
    severity: str,
) -> List[Dict]:
    """Get findings filtered by severity."""
    
    findings_json_path = Path(findings_json_path)
    if not findings_json_path.exists():
        return []
    
    data = json.loads(findings_json_path.read_text(encoding="utf-8"))
    
    by_severity = data.get("by_severity", {})
    return by_severity.get(severity.upper(), [])


def get_findings_by_type(
    findings_json_path: Path | str,
    issue_type: str,
) -> List[Dict]:
    """Get findings filtered by type (BUG, VULNERABILITY, CODE_SMELL)."""
    
    findings_json_path = Path(findings_json_path)
    if not findings_json_path.exists():
        return []
    
    data = json.loads(findings_json_path.read_text(encoding="utf-8"))
    
    by_type = data.get("by_type", {})
    return by_type.get(issue_type.upper(), [])


def _group_by_file(findings: List[SonarQubeFinding]) -> Dict[str, List[Dict]]:
    """Group findings by file path."""
    from dataclasses import asdict
    grouped = {}
    for finding in findings:
        if finding.file_path not in grouped:
            grouped[finding.file_path] = []
        grouped[finding.file_path].append(asdict(finding))
    return grouped


def _group_by_severity(findings: List[SonarQubeFinding]) -> Dict[str, List[Dict]]:
    """Group findings by severity."""
    from dataclasses import asdict
    grouped = {}
    for finding in findings:
        severity = finding.severity.upper()
        if severity not in grouped:
            grouped[severity] = []
        grouped[severity].append(asdict(finding))
    return grouped


def _group_by_type(findings: List[SonarQubeFinding]) -> Dict[str, List[Dict]]:
    """Group findings by type."""
    from dataclasses import asdict
    grouped = {}
    for finding in findings:
        issue_type = finding.type.upper()
        if issue_type not in grouped:
            grouped[issue_type] = []
        grouped[issue_type].append(asdict(finding))
    return grouped


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

