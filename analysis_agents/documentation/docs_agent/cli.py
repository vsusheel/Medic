"""Command-line interface for the documentation analysis agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .analyzer import DocumentationAnalyzer
from .markdown import generate_report


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Analyze documentation for Python repositories.",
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
        default="docs_report.md",
        help="Markdown output file path (default: docs_report.md).",
    )
    parser.add_argument(
        "--context",
        "--sbom",
        type=str,
        default=None,
        dest="context",
        help="Path to context snapshot/SBOM markdown file from context agent. Use this to get file list and project metadata.",
    )
    parser.add_argument(
        "--no-check-readme",
        action="store_true",
        help="Skip README analysis.",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format (default: markdown).",
    )

    args = parser.parse_args(argv)

    repo_path = Path(args.repo).expanduser().resolve()
    analyzer = DocumentationAnalyzer(repo_path, check_readme=not args.no_check_readme)

    context_path = None
    if args.context:
        context_path = Path(args.context).expanduser().resolve()

    issues, metrics = analyzer.analyze(context_path=context_path)

    if args.format == "markdown":
        report = generate_report(issues, metrics, str(repo_path))
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(report, encoding="utf-8")
        print(f"Documentation report written to: {output_path}")
        print(f"Found {len(issues)} documentation issue(s) across {len(metrics)} file(s)")
    else:
        print("JSON format not yet implemented")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

