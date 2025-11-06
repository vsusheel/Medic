"""Markdown report generation for security analysis."""

from __future__ import annotations

from io import StringIO
from typing import List

from .analyzer import SecurityIssue


def generate_report(issues: List[SecurityIssue], repo_path: str) -> str:
    """Generate markdown security report."""
    buffer = StringIO()
    write = buffer.write

    write("# Security Analysis Report\n\n")
    write(f"**Repository:** `{repo_path}`\n")
    write(f"**Generated at:** {get_current_timestamp()}\n\n")

    # Summary
    write("## Executive Summary\n\n")
    summary = _generate_summary(issues)
    write(summary)
    write("\n")

    # Group by severity
    by_severity = _group_by_severity(issues)
    
    for severity in ["critical", "high", "medium", "low"]:
        if severity in by_severity:
            write(f"## {severity.capitalize()} Severity Issues\n\n")
            for issue in by_severity[severity]:
                _write_issue(write, issue)
            write("\n")

    # Group by category
    write("## Issues by Category\n\n")
    by_category = _group_by_category(issues)
    for category, category_issues in sorted(by_category.items()):
        write(f"### {category}\n\n")
        write(f"**Count:** {len(category_issues)}\n\n")
        for issue in category_issues:
            _write_issue(write, issue, brief=True)
        write("\n")

    # Recommendations
    write("## Recommendations\n\n")
    write(_generate_recommendations(issues))
    write("\n")

    return buffer.getvalue()


def _generate_summary(issues: List[SecurityIssue]) -> str:
    """Generate executive summary."""
    counts = {}
    for issue in issues:
        counts[issue.severity] = counts.get(issue.severity, 0) + 1
    
    summary = f"**Total Issues Found:** {len(issues)}\n\n"
    summary += "**Breakdown by Severity:**\n"
    for severity in ["critical", "high", "medium", "low"]:
        count = counts.get(severity, 0)
        if count > 0:
            summary += f"- {severity.capitalize()}: {count}\n"
    
    if len(issues) == 0:
        summary += "\n✅ No security issues detected.\n"
    elif counts.get("critical", 0) > 0 or counts.get("high", 0) > 0:
        summary += "\n⚠️ **Action Required:** Critical or high severity issues found.\n"
    else:
        summary += "\n✅ No critical or high severity issues found.\n"
    
    return summary


def _group_by_severity(issues: List[SecurityIssue]) -> dict:
    """Group issues by severity."""
    grouped = {}
    for issue in issues:
        if issue.severity not in grouped:
            grouped[issue.severity] = []
        grouped[issue.severity].append(issue)
    return grouped


def _group_by_category(issues: List[SecurityIssue]) -> dict:
    """Group issues by category."""
    grouped = {}
    for issue in issues:
        if issue.category not in grouped:
            grouped[issue.category] = []
        grouped[issue.category].append(issue)
    return grouped


def _write_issue(write, issue: SecurityIssue, brief: bool = False) -> None:
    """Write a single issue to the report."""
    location = f"`{issue.file_path}`"
    if issue.line_number:
        location += f" (line {issue.line_number})"
    
    write(f"### {issue.title}\n\n")
    write(f"- **Severity:** {issue.severity.capitalize()}\n")
    write(f"- **Category:** {issue.category}\n")
    write(f"- **Location:** {location}\n")
    write(f"- **Description:** {issue.description}\n\n")
    
    if not brief:
        write(f"**Recommendation:**\n")
        write(f"> {issue.recommendation}\n\n")
        
        if issue.references:
            write(f"**References:**\n")
            for ref in issue.references:
                write(f"- {ref}\n")
            write("\n")


def _generate_recommendations(issues: List[SecurityIssue]) -> str:
    """Generate prioritized recommendations."""
    recs = []
    
    critical_count = sum(1 for i in issues if i.severity == "critical")
    high_count = sum(1 for i in issues if i.severity == "high")
    
    if critical_count > 0:
        recs.append(f"1. **URGENT:** Address {critical_count} critical severity issue(s) immediately")
    if high_count > 0:
        recs.append(f"2. **HIGH PRIORITY:** Review and fix {high_count} high severity issue(s)")
    
    recs.append("3. Implement automated security scanning in CI/CD pipeline")
    recs.append("4. Use dependency vulnerability scanning tools (safety, pip-audit)")
    recs.append("5. Implement secret management (environment variables, secrets managers)")
    recs.append("6. Regular security code reviews")
    
    if not recs:
        return "No specific recommendations at this time.\n"
    
    return "\n".join(recs) + "\n"


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

