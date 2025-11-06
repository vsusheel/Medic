"""Command-line interface for the security analysis agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .analyzer import SecurityAnalyzer
from .markdown import generate_report


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Analyze Python repositories for security vulnerabilities.",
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
        default="security_report.md",
        help="Markdown output file path (default: security_report.md).",
    )
    parser.add_argument(
        "--context",
        "--sbom",
        type=str,
        default=None,
        dest="context",
        help="Path to context snapshot/SBOM markdown file from context agent. Use this to analyze dependencies from SBOM.",
    )
    parser.add_argument(
        "--severity",
        choices=["low", "medium", "high", "critical"],
        default="low",
        help="Minimum severity level to report (default: low).",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format (default: markdown).",
    )

    args = parser.parse_args(argv)

    repo_path = Path(args.repo).expanduser().resolve()
    analyzer = SecurityAnalyzer(repo_path)

    context_path = None
    if args.context:
        context_path = Path(args.context).expanduser().resolve()

    issues = analyzer.analyze(context_path=context_path)

    # Filter by severity
    severity_map = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    min_severity = severity_map.get(args.severity, 1)
    issues = [i for i in issues if severity_map.get(i.severity, 0) >= min_severity]

    if args.format == "markdown":
        report = generate_report(issues, str(repo_path))
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(report, encoding="utf-8")
        print(f"Security report written to: {output_path}")
        print(f"Found {len(issues)} security issue(s)")
    else:
        # JSON output would go here
        print("JSON format not yet implemented")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

