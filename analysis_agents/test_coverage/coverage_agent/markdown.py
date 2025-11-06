"""Markdown report generation for test coverage analysis."""

from __future__ import annotations

from io import StringIO
from typing import List

from .analyzer import CoverageIssue, CoverageMetrics


def generate_report(issues: List[CoverageIssue], metrics: List[CoverageMetrics], overall_coverage: float, repo_path: str, threshold: float) -> str:
    """Generate markdown coverage report."""
    buffer = StringIO()
    write = buffer.write

    write("# Test Coverage Analysis Report\n\n")
    write(f"**Repository:** `{repo_path}`\n")
    write(f"**Generated at:** {get_current_timestamp()}\n")
    write(f"**Coverage Threshold:** {threshold}%\n\n")

    # Summary
    write("## Executive Summary\n\n")
    write(_generate_summary(issues, metrics, overall_coverage, threshold))
    write("\n")

    # Coverage Overview
    write("## Coverage Overview\n\n")
    write(_generate_coverage_table(metrics, threshold))
    write("\n")

    # Issues
    write("## Coverage Issues\n\n")
    by_category = _group_by_category(issues)
    for category, category_issues in sorted(by_category.items()):
        write(f"### {category}\n\n")
        for issue in category_issues[:10]:
            _write_issue(write, issue)
        if len(category_issues) > 10:
            write(f"\n*... and {len(category_issues) - 10} more issues*\n")
        write("\n")

    # Recommendations
    write("## Recommendations\n\n")
    write(_generate_recommendations(issues, metrics, overall_coverage, threshold))
    write("\n")

    return buffer.getvalue()


def _generate_summary(issues: List[CoverageIssue], metrics: List[CoverageMetrics], overall_coverage: float, threshold: float) -> str:
    """Generate executive summary."""
    total_files = len(metrics)
    total_issues = len(issues)
    files_below_threshold = sum(1 for m in metrics if m.coverage_percentage < threshold)

    summary = f"**Overall Coverage:** {overall_coverage:.1f}%\n"
    summary += f"**Files Analyzed:** {total_files}\n"
    summary += f"**Files Below Threshold:** {files_below_threshold}\n"
    summary += f"**Total Issues:** {total_issues}\n\n"

    if overall_coverage >= threshold:
        summary += f"✅ **Coverage target met** ({overall_coverage:.1f}% >= {threshold}%)\n"
    else:
        summary += f"⚠️ **Coverage below target** ({overall_coverage:.1f}% < {threshold}%)\n"

    return summary


def _generate_coverage_table(metrics: List[CoverageMetrics], threshold: float) -> str:
    """Generate coverage table."""
    if not metrics:
        return "No coverage data available.\n"

    table = "| File | Coverage | Lines | Functions | Classes | Status |\n"
    table += "| --- | ---: | ---: | ---: | ---: | --- |\n"

    for m in sorted(metrics, key=lambda x: x.coverage_percentage)[:20]:
        status = "✅" if m.coverage_percentage >= threshold else "⚠️"
        table += f"| `{m.file_path}` | {m.coverage_percentage:.1f}% | {m.covered_lines}/{m.total_lines} | {m.covered_functions}/{m.functions} | {m.covered_classes}/{m.classes} | {status} |\n"

    if len(metrics) > 20:
        table += f"\n*... and {len(metrics) - 20} more files*\n"

    return table


def _group_by_category(issues: List[CoverageIssue]) -> dict:
    """Group issues by category."""
    grouped = {}
    for issue in issues:
        if issue.category not in grouped:
            grouped[issue.category] = []
        grouped[issue.category].append(issue)
    return grouped


def _write_issue(write, issue: CoverageIssue) -> None:
    """Write a single issue."""
    location = f"`{issue.file_path}`"
    if issue.line_number:
        location += f" (line {issue.line_number})"

    write(f"- **{issue.title}**\n")
    write(f"  - Location: {location}\n")
    write(f"  - Description: {issue.description}\n")
    write(f"  - Recommendation: {issue.recommendation}\n\n")


def _generate_recommendations(issues: List[CoverageIssue], metrics: List[CoverageMetrics], overall_coverage: float, threshold: float) -> str:
    """Generate recommendations."""
    recs = []

    if overall_coverage < threshold:
        recs.append(f"1. **Increase overall coverage** from {overall_coverage:.1f}% to at least {threshold}%")

    missing_tests = sum(1 for i in issues if i.category == "Missing Tests")
    if missing_tests > 0:
        recs.append(f"2. Create test files for {missing_tests} file(s) without test coverage")

    low_coverage = sum(1 for m in metrics if m.coverage_percentage < threshold)
    if low_coverage > 0:
        recs.append(f"3. Improve coverage for {low_coverage} file(s) below threshold")

    recs.append("4. Use coverage.py or similar tools for accurate coverage measurement")
    recs.append("5. Integrate coverage reporting into CI/CD pipeline")
    recs.append("6. Aim for 100% coverage on critical paths and business logic")

    if not recs:
        return "No specific recommendations at this time.\n"

    return "\n".join(recs) + "\n"


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

