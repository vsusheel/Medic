"""Command-line interface for the summary agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .aggregator import SummaryAggregator
from .markdown import generate_report


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate analysis results from all agents into a comprehensive summary.",
    )
    parser.add_argument(
        "repo",
        nargs="?",
        default=".",
        help="Path to the repository root (default: current directory).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="summary_report.md",
        help="Markdown output file path (default: summary_report.md).",
    )
    parser.add_argument(
        "--context",
        type=str,
        default="context_snapshot.md",
        help="Path to context snapshot (default: context_snapshot.md).",
    )
    parser.add_argument(
        "--security-report",
        type=str,
        default="security_report.md",
        help="Path to security analysis report (default: security_report.md).",
    )
    parser.add_argument(
        "--quality-report",
        type=str,
        default="quality_report.md",
        help="Path to code quality report (default: quality_report.md).",
    )
    parser.add_argument(
        "--coverage-report",
        type=str,
        default="coverage_report.md",
        help="Path to test coverage report (default: coverage_report.md).",
    )
    parser.add_argument(
        "--docs-report",
        type=str,
        default="docs_report.md",
        help="Path to documentation report (default: docs_report.md).",
    )
    parser.add_argument(
        "--sonarqube-report",
        type=str,
        default=None,
        help="Path to SonarQube findings report (optional).",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "html", "json"],
        default="markdown",
        help="Output format (default: markdown).",
    )

    args = parser.parse_args(argv)

    repo_path = Path(args.repo).expanduser().resolve()
    aggregator = SummaryAggregator(repo_path)

    # Resolve report paths relative to repo
    context_path = (repo_path / args.context) if args.context else None
    security_path = (repo_path / args.security_report) if args.security_report else None
    quality_path = (repo_path / args.quality_report) if args.quality_report else None
    coverage_path = (repo_path / args.coverage_report) if args.coverage_report else None
    docs_path = (repo_path / args.docs_report) if args.docs_report else None
    sonarqube_path = (repo_path / args.sonarqube_report) if args.sonarqube_report else None

    reports, metrics = aggregator.aggregate(
        context_path=context_path,
        security_path=security_path,
        quality_path=quality_path,
        coverage_path=coverage_path,
        docs_path=docs_path,
        sonarqube_path=sonarqube_path,
    )

    if args.format == "markdown":
        report = generate_report(reports, metrics, str(repo_path))
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(report, encoding="utf-8")
        print(f"Summary report written to: {output_path}")
        print(f"Aggregated {len(reports)} agent report(s)")
        print(f"Total issues: {metrics.total_issues}")
    else:
        print(f"{args.format} format not yet implemented")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

