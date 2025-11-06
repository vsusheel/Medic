"""Markdown report generation for SonarQube findings."""

from __future__ import annotations

from io import StringIO
from typing import List, Optional

from .parser import SonarQubeFinding, SonarQubeMetrics


def generate_report(findings: List[SonarQubeFinding], metrics: SonarQubeMetrics, csv_path: str, repo_path: Optional[str] = None) -> str:
    """Generate markdown report from SonarQube findings."""
    buffer = StringIO()
    write = buffer.write

    write("# SonarQube Findings Report\n\n")
    write(f"**CSV Source:** `{csv_path}`\n")
    if repo_path:
        write(f"**Repository:** `{repo_path}`\n")
    write(f"**Generated at:** {get_current_timestamp()}\n\n")

    # Summary
    write("## Executive Summary\n\n")
    write(_generate_summary(metrics))
    write("\n")

    # Metrics Overview
    write("## Metrics Overview\n\n")
    write(_generate_metrics_table(metrics))
    write("\n")

    # Findings by Severity
    write("## Findings by Severity\n\n")
    by_severity = _group_by_severity(findings)
    
    for severity in ["BLOCKER", "CRITICAL", "MAJOR", "MINOR", "INFO"]:
        if severity in by_severity:
            write(f"### {severity} ({len(by_severity[severity])} issues)\n\n")
            for finding in by_severity[severity][:20]:  # Limit to top 20 per severity
                _write_finding(write, finding)
            if len(by_severity[severity]) > 20:
                write(f"\n*... and {len(by_severity[severity]) - 20} more {severity} issues*\n")
            write("\n")

    # Findings by Type
    write("## Findings by Type\n\n")
    by_type = _group_by_type(findings)
    for issue_type, type_findings in sorted(by_type.items(), key=lambda x: len(x[1]), reverse=True):
        write(f"### {issue_type} ({len(type_findings)} issues)\n\n")
        for finding in type_findings[:10]:
            _write_finding(write, finding, brief=True)
        if len(type_findings) > 10:
            write(f"\n*... and {len(type_findings) - 10} more {issue_type} issues*\n")
        write("\n")

    # Findings by File
    write("## Findings by File\n\n")
    by_file = _group_by_file(findings)
    for file_path, file_findings in sorted(by_file.items(), key=lambda x: len(x[1]), reverse=True)[:20]:
        write(f"### `{file_path}` ({len(file_findings)} issues)\n\n")
        for finding in file_findings[:5]:
            _write_finding(write, finding, brief=True)
        if len(file_findings) > 5:
            write(f"\n*... and {len(file_findings) - 5} more issues in this file*\n")
        write("\n")

    # Recommendations
    write("## Recommendations\n\n")
    write(_generate_recommendations(findings, metrics))
    write("\n")

    return buffer.getvalue()


def _generate_summary(metrics: SonarQubeMetrics) -> str:
    """Generate executive summary."""
    summary = f"**Total Findings:** {metrics.total_findings}\n"
    summary += f"**Files Affected:** {metrics.files_affected}\n\n"
    
    summary += "**Breakdown by Severity:**\n"
    summary += f"- Blocker: {metrics.blocker_count}\n"
    summary += f"- Critical: {metrics.critical_count}\n"
    summary += f"- Major: {metrics.major_count}\n"
    summary += f"- Minor: {metrics.minor_count}\n"
    summary += f"- Info: {metrics.info_count}\n\n"
    
    if metrics.blocker_count > 0 or metrics.critical_count > 0:
        summary += "⚠️ **Action Required:** Blocker or Critical severity issues found.\n"
    elif metrics.major_count > 10:
        summary += "⚠️ **Attention Needed:** Multiple major severity issues found.\n"
    else:
        summary += "✅ **Status:** No critical issues found.\n"
    
    return summary


def _generate_metrics_table(metrics: SonarQubeMetrics) -> str:
    """Generate metrics table."""
    table = "| Metric | Count |\n"
    table += "| --- | ---: |\n"
    table += f"| Total Findings | {metrics.total_findings} |\n"
    table += f"| Files Affected | {metrics.files_affected} |\n"
    table += f"| Blocker | {metrics.blocker_count} |\n"
    table += f"| Critical | {metrics.critical_count} |\n"
    table += f"| Major | {metrics.major_count} |\n"
    table += f"| Minor | {metrics.minor_count} |\n"
    table += f"| Info | {metrics.info_count} |\n"
    
    return table


def _group_by_severity(findings: List[SonarQubeFinding]) -> dict:
    """Group findings by severity."""
    grouped = {}
    for finding in findings:
        severity = finding.severity.upper()
        if severity not in grouped:
            grouped[severity] = []
        grouped[severity].append(finding)
    return grouped


def _group_by_type(findings: List[SonarQubeFinding]) -> dict:
    """Group findings by type."""
    grouped = {}
    for finding in findings:
        issue_type = finding.type.upper()
        if issue_type not in grouped:
            grouped[issue_type] = []
        grouped[issue_type].append(finding)
    return grouped


def _group_by_file(findings: List[SonarQubeFinding]) -> dict:
    """Group findings by file."""
    grouped = {}
    for finding in findings:
        if finding.file_path not in grouped:
            grouped[finding.file_path] = []
        grouped[finding.file_path].append(finding)
    return grouped


def _write_finding(write, finding: SonarQubeFinding, brief: bool = False) -> None:
    """Write a single finding."""
    location = f"`{finding.file_path}`"
    if finding.line_number:
        location += f" (line {finding.line_number})"
    
    severity_emoji = {
        "BLOCKER": "🔴",
        "CRITICAL": "🟠",
        "MAJOR": "🟡",
        "MINOR": "🟢",
        "INFO": "ℹ️",
    }.get(finding.severity.upper(), "•")
    
    write(f"{severity_emoji} **{finding.rule_name}** ({finding.severity})\n")
    write(f"- Location: {location}\n")
    write(f"- Message: {finding.message}\n")
    
    if not brief:
        if finding.effort:
            write(f"- Effort: {finding.effort}\n")
        if finding.type:
            write(f"- Type: {finding.type}\n")
        if finding.status:
            write(f"- Status: {finding.status}\n")
        if finding.rule_key:
            write(f"- Rule Key: `{finding.rule_key}`\n")
    
    write("\n")


def _generate_recommendations(findings: List[SonarQubeFinding], metrics: SonarQubeMetrics) -> str:
    """Generate recommendations."""
    recs = []
    
    if metrics.blocker_count > 0:
        recs.append(f"1. **URGENT:** Address {metrics.blocker_count} blocker issue(s) immediately")
    
    if metrics.critical_count > 0:
        recs.append(f"2. **HIGH PRIORITY:** Fix {metrics.critical_count} critical issue(s)")
    
    if metrics.major_count > 10:
        recs.append(f"3. **PRIORITY:** Review and fix {metrics.major_count} major issue(s)")
    
    by_type = _group_by_type(findings)
    vulnerabilities = by_type.get("VULNERABILITY", [])
    if vulnerabilities:
        recs.append(f"4. **SECURITY:** Address {len(vulnerabilities)} security vulnerability(ies)")
    
    bugs = by_type.get("BUG", [])
    if bugs:
        recs.append(f"5. **BUGS:** Fix {len(bugs)} bug(s)")
    
    recs.append("6. Integrate SonarQube into CI/CD pipeline for continuous analysis")
    recs.append("7. Set up quality gates to prevent new issues")
    
    if not recs:
        return "No specific recommendations at this time.\n"
    
    return "\n".join(recs) + "\n"


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

