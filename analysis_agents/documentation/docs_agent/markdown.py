"""Markdown report generation for documentation analysis."""

from __future__ import annotations

from io import StringIO
from typing import List

from .analyzer import DocumentationIssue, DocumentationMetrics


def generate_report(issues: List[DocumentationIssue], metrics: List[DocumentationMetrics], repo_path: str) -> str:
    """Generate markdown documentation report."""
    buffer = StringIO()
    write = buffer.write

    write("# Documentation Analysis Report\n\n")
    write(f"**Repository:** `{repo_path}`\n")
    write(f"**Generated at:** {get_current_timestamp()}\n\n")

    # Summary
    write("## Executive Summary\n\n")
    write(_generate_summary(issues, metrics))
    write("\n")

    # Documentation Coverage
    write("## Documentation Coverage\n\n")
    write(_generate_coverage_table(metrics))
    write("\n")

    # Issues
    write("## Documentation Issues\n\n")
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
    write(_generate_recommendations(issues, metrics))
    write("\n")

    return buffer.getvalue()


def _generate_summary(issues: List[DocumentationIssue], metrics: List[DocumentationMetrics]) -> str:
    """Generate executive summary."""
    total_files = len(metrics)
    total_issues = len(issues)
    avg_coverage = sum(m.documentation_coverage for m in metrics) / max(total_files, 1)
    files_with_docstrings = sum(1 for m in metrics if m.has_docstring)

    summary = f"**Files Analyzed:** {total_files}\n"
    summary += f"**Files with Module Docstrings:** {files_with_docstrings}\n"
    summary += f"**Average Documentation Coverage:** {avg_coverage:.1f}%\n"
    summary += f"**Total Issues:** {total_issues}\n\n"

    if avg_coverage > 80:
        summary += "✅ **Good documentation coverage**\n"
    elif avg_coverage > 50:
        summary += "⚠️ **Moderate documentation coverage** - room for improvement\n"
    else:
        summary += "❌ **Low documentation coverage** - significant gaps found\n"

    return summary


def _generate_coverage_table(metrics: List[DocumentationMetrics]) -> str:
    """Generate coverage table."""
    if not metrics:
        return "No documentation metrics available.\n"

    table = "| File | Module Docstring | Functions | Documented | Classes | Documented | Coverage |\n"
    table += "| --- | --- | ---: | ---: | ---: | ---: | ---: |\n"

    for m in sorted(metrics, key=lambda x: x.documentation_coverage)[:20]:
        mod_doc = "✅" if m.has_docstring else "❌"
        table += f"| `{m.file_path}` | {mod_doc} | {m.functions} | {m.documented_functions} | {m.classes} | {m.documented_classes} | {m.documentation_coverage:.1f}% |\n"

    if len(metrics) > 20:
        table += f"\n*... and {len(metrics) - 20} more files*\n"

    return table


def _group_by_category(issues: List[DocumentationIssue]) -> dict:
    """Group issues by category."""
    grouped = {}
    for issue in issues:
        if issue.category not in grouped:
            grouped[issue.category] = []
        grouped[issue.category].append(issue)
    return grouped


def _write_issue(write, issue: DocumentationIssue) -> None:
    """Write a single issue."""
    location = f"`{issue.file_path}`"
    if issue.line_number:
        location += f" (line {issue.line_number})"

    write(f"- **{issue.title}**\n")
    write(f"  - Location: {location}\n")
    write(f"  - Description: {issue.description}\n")
    write(f"  - Recommendation: {issue.recommendation}\n\n")


def _generate_recommendations(issues: List[DocumentationIssue], metrics: List[DocumentationMetrics]) -> str:
    """Generate recommendations."""
    recs = []

    missing_docstrings = sum(1 for m in metrics if not m.has_docstring)
    if missing_docstrings > 0:
        recs.append(f"1. Add module docstrings to {missing_docstrings} file(s)")

    missing_function_docs = sum(1 for i in issues if i.category == "Function Documentation")
    if missing_function_docs > 0:
        recs.append(f"2. Add docstrings to {missing_function_docs} function(s)")

    missing_class_docs = sum(1 for i in issues if i.category == "Class Documentation")
    if missing_class_docs > 0:
        recs.append(f"3. Add docstrings to {missing_class_docs} class(es)")

    readme_issues = sum(1 for i in issues if i.category in {"README", "README Quality"})
    if readme_issues > 0:
        recs.append(f"4. Improve README.md ({readme_issues} issue(s) found)")

    recs.append("5. Follow PEP 257 docstring conventions")
    recs.append("6. Document all public APIs")
    recs.append("7. Include usage examples in docstrings")

    if not recs:
        return "No specific recommendations at this time.\n"

    return "\n".join(recs) + "\n"


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

