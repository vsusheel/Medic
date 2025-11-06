"""Markdown report generation for summary."""

from __future__ import annotations

from io import StringIO
from typing import List

from .aggregator import AgentReport, SummaryMetrics


def generate_report(reports: List[AgentReport], metrics: SummaryMetrics, repo_path: str) -> str:
    """Generate markdown summary report."""
    buffer = StringIO()
    write = buffer.write

    write("# Repository Analysis Summary Report\n\n")
    write(f"**Repository:** `{repo_path}`\n")
    write(f"**Generated at:** {get_current_timestamp()}\n\n")

    # Executive Summary
    write("## Executive Summary\n\n")
    write(_generate_executive_summary(metrics))
    write("\n")

    # Overall Scores
    write("## Overall Scores\n\n")
    write(_generate_scores_table(metrics))
    write("\n")

    # Agent Reports
    write("## Analysis Agent Reports\n\n")
    for report in reports:
        _write_agent_report(write, report)
    write("\n")

    # Key Findings
    write("## Key Findings\n\n")
    write(_generate_key_findings(reports, metrics))
    write("\n")

    # Prioritized Recommendations
    write("## Prioritized Recommendations\n\n")
    write(_generate_recommendations(reports, metrics))
    write("\n")

    # Risk Assessment
    write("## Risk Assessment\n\n")
    write(_generate_risk_assessment(metrics))
    write("\n")

    return buffer.getvalue()


def _generate_executive_summary(metrics: SummaryMetrics) -> str:
    """Generate executive summary."""
    summary = f"**Total Issues Found:** {metrics.total_issues}\n\n"
    summary += "**Issues by Severity:**\n"
    summary += f"- Critical: {metrics.critical_issues}\n"
    summary += f"- High: {metrics.high_issues}\n"
    summary += f"- Medium: {metrics.medium_issues}\n"
    summary += f"- Low/Info: {metrics.low_issues}\n\n"

    overall_score = (metrics.security_score + metrics.quality_score + metrics.coverage_score + metrics.documentation_score) / 4.0

    summary += f"**Overall Health Score:** {overall_score:.1f}/100\n\n"

    if overall_score >= 80:
        summary += "✅ **Repository is in good health**\n"
    elif overall_score >= 60:
        summary += "⚠️ **Repository needs attention** - some areas require improvement\n"
    else:
        summary += "❌ **Repository requires immediate attention** - significant issues found\n"

    return summary


def _generate_scores_table(metrics: SummaryMetrics) -> str:
    """Generate scores table."""
    table = "| Category | Score | Status |\n"
    table += "| --- | ---: | --- |\n"

    categories = [
        ("Security", metrics.security_score),
        ("Code Quality", metrics.quality_score),
        ("Test Coverage", metrics.coverage_score),
        ("Documentation", metrics.documentation_score),
    ]

    for category, score in categories:
        status = "✅" if score >= 80 else "⚠️" if score >= 60 else "❌"
        table += f"| {category} | {score:.1f}/100 | {status} |\n"

    return table


def _write_agent_report(write, report: AgentReport) -> None:
    """Write a single agent report section."""
    write(f"### {report.agent_name}\n\n")
    write(f"**Report:** `{report.report_path.name}`\n")
    write(f"**Issues Found:** {report.issues_count}\n\n")
    write(f"**Summary:** {report.summary}\n\n")

    if report.severity_breakdown:
        write("**Severity Breakdown:**\n")
        for severity, count in sorted(report.severity_breakdown.items(), key=lambda x: x[1], reverse=True):
            write(f"- {severity.capitalize()}: {count}\n")
        write("\n")


def _generate_key_findings(reports: List[AgentReport], metrics: SummaryMetrics) -> str:
    """Generate key findings."""
    findings = []

    if metrics.critical_issues > 0:
        findings.append(f"🔴 **{metrics.critical_issues} critical security issue(s)** require immediate attention")

    if metrics.high_issues > 0:
        findings.append(f"🟠 **{metrics.high_issues} high severity issue(s)** should be addressed soon")

    security_report = next((r for r in reports if r.agent_name == "Security Agent"), None)
    if security_report and security_report.issues_count > 0:
        findings.append(f"Security analysis found {security_report.issues_count} issue(s)")

    coverage_report = next((r for r in reports if r.agent_name == "Test Coverage Agent"), None)
    if coverage_report:
        if metrics.coverage_score < 80:
            findings.append(f"Test coverage is {metrics.coverage_score:.1f}% - below recommended threshold")

    docs_report = next((r for r in reports if r.agent_name == "Documentation Agent"), None)
    if docs_report and docs_report.issues_count > 0:
        findings.append(f"Documentation analysis found {docs_report.issues_count} issue(s)")

    if not findings:
        return "✅ No critical issues found. Repository is in good shape.\n"

    return "\n".join(f"- {f}" for f in findings) + "\n"


def _generate_recommendations(reports: List[AgentReport], metrics: SummaryMetrics) -> str:
    """Generate prioritized recommendations."""
    recs = []

    if metrics.critical_issues > 0:
        recs.append(f"1. **URGENT:** Address {metrics.critical_issues} critical security issue(s) immediately")

    if metrics.high_issues > 0:
        recs.append(f"2. **HIGH PRIORITY:** Fix {metrics.high_issues} high severity issue(s)")

    if metrics.security_score < 80:
        recs.append("3. Improve security posture - review and fix security vulnerabilities")

    if metrics.quality_score < 80:
        recs.append("4. Refactor code to improve quality and maintainability")

    if metrics.coverage_score < 80:
        recs.append(f"5. Increase test coverage from {metrics.coverage_score:.1f}% to at least 80%")

    if metrics.documentation_score < 80:
        recs.append("6. Improve documentation coverage and quality")

    recs.append("7. Implement automated analysis in CI/CD pipeline")
    recs.append("8. Schedule regular code reviews and audits")

    return "\n".join(recs) + "\n"


def _generate_risk_assessment(metrics: SummaryMetrics) -> str:
    """Generate risk assessment."""
    assessment = "**Risk Level:** "

    if metrics.critical_issues > 0 or metrics.security_score < 50:
        assessment += "🔴 **CRITICAL**\n"
        assessment += "Immediate action required. Critical security vulnerabilities pose significant risk.\n"
    elif metrics.high_issues > 5 or metrics.security_score < 70:
        assessment += "🟠 **HIGH**\n"
        assessment += "Significant issues need to be addressed promptly.\n"
    elif metrics.total_issues > 20 or any(score < 70 for score in [metrics.quality_score, metrics.coverage_score, metrics.documentation_score]):
        assessment += "🟡 **MEDIUM**\n"
        assessment += "Some areas require attention but overall risk is manageable.\n"
    else:
        assessment += "🟢 **LOW**\n"
        assessment += "Repository is in good health with manageable risk levels.\n"

    return assessment


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

