"""Markdown report generation for code quality analysis."""

from __future__ import annotations

from io import StringIO
from typing import List

from .analyzer import FileMetrics, QualityIssue


def generate_report(issues: List[QualityIssue], metrics: List[FileMetrics], repo_path: str, threshold: int) -> str:
    """Generate markdown quality report."""
    buffer = StringIO()
    write = buffer.write

    write("# Code Quality Analysis Report\n\n")
    write(f"**Repository:** `{repo_path}`\n")
    write(f"**Generated at:** {get_current_timestamp()}\n")
    write(f"**Complexity Threshold:** {threshold}\n\n")

    # Summary
    write("## Executive Summary\n\n")
    write(_generate_summary(issues, metrics))
    write("\n")

    # Overall Metrics
    write("## Overall Metrics\n\n")
    write(_generate_metrics_table(metrics))
    write("\n")

    # Issues by Category
    write("## Issues by Category\n\n")
    by_category = _group_by_category(issues)
    for category, category_issues in sorted(by_category.items()):
        write(f"### {category}\n\n")
        write(f"**Count:** {len(category_issues)}\n\n")
        for issue in category_issues[:10]:  # Limit to top 10 per category
            _write_issue(write, issue)
        if len(category_issues) > 10:
            write(f"\n*... and {len(category_issues) - 10} more issues in this category*\n")
        write("\n")

    # Complexity Hotspots
    write("## Complexity Hotspots\n\n")
    high_complexity = [m for m in metrics if m.max_complexity > threshold]
    if high_complexity:
        write("| File | Max Complexity | Functions | Classes | Maintainability Index |\n")
        write("| --- | ---: | ---: | ---: | ---: |\n")
        for m in sorted(high_complexity, key=lambda x: x.max_complexity, reverse=True)[:10]:
            write(f"| `{m.file_path}` | {m.max_complexity} | {m.functions} | {m.classes} | {m.maintainability_index:.1f} |\n")
    else:
        write("No files exceed the complexity threshold.\n")
    write("\n")

    # Recommendations
    write("## Recommendations\n\n")
    write(_generate_recommendations(issues, metrics))
    write("\n")

    return buffer.getvalue()


def _generate_summary(issues: List[QualityIssue], metrics: List[FileMetrics]) -> str:
    """Generate executive summary."""
    total_files = len(metrics)
    total_issues = len(issues)
    avg_complexity = sum(m.complexity for m in metrics) / max(total_files, 1)
    avg_maintainability = sum(m.maintainability_index for m in metrics) / max(total_files, 1)

    summary = f"**Total Files Analyzed:** {total_files}\n"
    summary += f"**Total Issues Found:** {total_issues}\n"
    summary += f"**Average Complexity:** {avg_complexity:.1f}\n"
    summary += f"**Average Maintainability Index:** {avg_maintainability:.1f}/100\n\n"

    if avg_maintainability > 80:
        summary += "✅ **Excellent maintainability**\n"
    elif avg_maintainability > 60:
        summary += "⚠️ **Good maintainability** - some areas for improvement\n"
    else:
        summary += "❌ **Low maintainability** - significant refactoring recommended\n"

    return summary


def _generate_metrics_table(metrics: List[FileMetrics]) -> str:
    """Generate metrics table."""
    if not metrics:
        return "No metrics available.\n"

    table = "| File | LOC | Complexity | Max Complexity | Functions | Classes | Maintainability |\n"
    table += "| --- | ---: | ---: | ---: | ---: | ---: | ---: |\n"

    for m in sorted(metrics, key=lambda x: x.complexity, reverse=True)[:20]:
        table += f"| `{m.file_path}` | {m.lines_of_code} | {m.complexity} | {m.max_complexity} | {m.functions} | {m.classes} | {m.maintainability_index:.1f} |\n"

    if len(metrics) > 20:
        table += f"\n*... and {len(metrics) - 20} more files*\n"

    return table


def _group_by_category(issues: List[QualityIssue]) -> dict:
    """Group issues by category."""
    grouped = {}
    for issue in issues:
        if issue.category not in grouped:
            grouped[issue.category] = []
        grouped[issue.category].append(issue)
    return grouped


def _write_issue(write, issue: QualityIssue) -> None:
    """Write a single issue."""
    location = f"`{issue.file_path}`"
    if issue.line_number:
        location += f" (line {issue.line_number})"

    write(f"- **{issue.title}**\n")
    write(f"  - Location: {location}\n")
    write(f"  - Description: {issue.description}\n")
    if issue.complexity:
        write(f"  - Complexity: {issue.complexity}\n")
    write(f"  - Recommendation: {issue.recommendation}\n\n")


def _generate_recommendations(issues: List[QualityIssue], metrics: List[FileMetrics]) -> str:
    """Generate recommendations."""
    recs = []

    high_complexity_count = sum(1 for m in metrics if m.max_complexity > 10)
    if high_complexity_count > 0:
        recs.append(f"1. Refactor {high_complexity_count} file(s) with high cyclomatic complexity")

    long_functions = sum(1 for i in issues if i.category == "Function Length")
    if long_functions > 0:
        recs.append(f"2. Break down {long_functions} long function(s) into smaller, more manageable pieces")

    style_issues = sum(1 for i in issues if i.category == "Style")
    if style_issues > 0:
        recs.append(f"3. Fix {style_issues} style issue(s) to improve code readability")

    recs.append("4. Consider using automated code formatting tools (black, ruff)")
    recs.append("5. Implement code review processes to catch quality issues early")

    if not recs:
        return "No specific recommendations at this time.\n"

    return "\n".join(recs) + "\n"


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

