"""Command-line interface for the SonarQube agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .parser import SonarQubeParser
from .markdown import generate_report
from .sharing import export_for_agents


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Parse SonarQube CSV findings and generate reports. Shares findings with analysis agents and context agent.",
    )
    parser.add_argument(
        "csv_file",
        help="Path to SonarQube CSV export file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="sonarqube_report.md",
        help="Markdown output file path (default: sonarqube_report.md).",
    )
    parser.add_argument(
        "--repo",
        type=str,
        default=None,
        help="Path to repository root (for path normalization).",
    )
    parser.add_argument(
        "--context",
        "--sbom",
        type=str,
        default=None,
        dest="context",
        help="Path to context snapshot/SBOM markdown file from context agent. Use this to enhance findings with repository context.",
    )
    parser.add_argument(
        "--severity",
        choices=["info", "minor", "major", "critical", "blocker"],
        default="info",
        help="Minimum severity level to include (default: info).",
    )
    parser.add_argument(
        "--export-json",
        type=str,
        default=None,
        help="Export findings as JSON for use by other agents (optional).",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format (default: markdown).",
    )

    args = parser.parse_args(argv)

    csv_path = Path(args.csv_file).expanduser().resolve()
    repo_path = Path(args.repo).expanduser().resolve() if args.repo else None
    context_path = Path(args.context).expanduser().resolve() if args.context else None

    parser_instance = SonarQubeParser(csv_path, repo_path=repo_path)
    findings, metrics = parser_instance.parse(context_path=context_path)

    # Filter by severity
    severity_order = {"info": 1, "minor": 2, "major": 3, "critical": 4, "blocker": 5}
    min_severity = severity_order.get(args.severity.lower(), 1)
    severity_map = {"INFO": 1, "MINOR": 2, "MAJOR": 3, "CRITICAL": 4, "BLOCKER": 5}
    findings = [f for f in findings if severity_map.get(f.severity.upper(), 0) >= min_severity]

    if args.format == "markdown":
        report = generate_report(findings, metrics, str(csv_path), str(repo_path) if repo_path else None)
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(report, encoding="utf-8")
        print(f"SonarQube report written to: {output_path}")
        print(f"Found {len(findings)} finding(s) in {metrics.files_affected} file(s)")
        
        # Also export JSON if requested
        if args.export_json:
            export_for_agents(findings, metrics, args.export_json, str(csv_path))
            print(f"JSON export for other agents written to: {args.export_json}")
    else:
        # JSON export for other agents
        export_path = args.export_json or args.output
        export_for_agents(findings, metrics, export_path, str(csv_path))
        print(f"SonarQube findings exported to: {export_path}")
        print(f"Found {len(findings)} finding(s) - JSON ready for use by other agents")

    return 0


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


if __name__ == "__main__":
    raise SystemExit(main())

