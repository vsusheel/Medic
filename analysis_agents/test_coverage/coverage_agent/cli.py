"""Command-line interface for the test coverage analysis agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .analyzer import CoverageAnalyzer
from .markdown import generate_report


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Analyze test coverage for Python repositories.",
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
        default="coverage_report.md",
        help="Markdown output file path (default: coverage_report.md).",
    )
    parser.add_argument(
        "--context",
        "--sbom",
        type=str,
        default=None,
        dest="context",
        help="Path to context snapshot/SBOM markdown file from context agent. Use this to get file list and structure.",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=80.0,
        help="Minimum coverage threshold percentage (default: 80.0).",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json", "html"],
        default="markdown",
        help="Output format (default: markdown).",
    )

    args = parser.parse_args(argv)

    repo_path = Path(args.repo).expanduser().resolve()
    analyzer = CoverageAnalyzer(repo_path, threshold=args.threshold)

    context_path = None
    if args.context:
        context_path = Path(args.context).expanduser().resolve()

    issues, metrics, overall_coverage = analyzer.analyze(context_path=context_path)

    if args.format == "markdown":
        report = generate_report(issues, metrics, overall_coverage, str(repo_path), args.threshold)
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(report, encoding="utf-8")
        print(f"Coverage report written to: {output_path}")
        print(f"Overall coverage: {overall_coverage:.1f}%")
        print(f"Found {len(issues)} coverage issue(s)")
    else:
        print(f"{args.format} format not yet implemented")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

