"""Aggregates analysis results from all agents."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class AgentReport:
    """Represents an analysis report from an agent."""

    agent_name: str
    report_path: Path
    issues_count: int
    summary: str
    severity_breakdown: Dict[str, int]


@dataclass
class SummaryMetrics:
    """Overall summary metrics."""

    total_issues: int
    critical_issues: int
    high_issues: int
    medium_issues: int
    low_issues: int
    security_score: float
    quality_score: float
    coverage_score: float
    documentation_score: float


class SummaryAggregator:
    """Aggregates findings from all analysis agents."""

    def __init__(self, repo_path: Path | str):
        self.repo_path = Path(repo_path).expanduser().resolve()
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    def aggregate(
        self,
        context_path: Optional[Path] = None,
        security_path: Optional[Path] = None,
        quality_path: Optional[Path] = None,
        coverage_path: Optional[Path] = None,
        docs_path: Optional[Path] = None,
        sonarqube_path: Optional[Path] = None,
    ) -> tuple[List[AgentReport], SummaryMetrics]:
        """Aggregate reports from all agents."""
        reports: List[AgentReport] = []

        # Parse each report
        if context_path and context_path.exists():
            reports.append(self._parse_context_report(context_path))

        if security_path and security_path.exists():
            reports.append(self._parse_security_report(security_path))

        if quality_path and quality_path.exists():
            reports.append(self._parse_quality_report(quality_path))

        if coverage_path and coverage_path.exists():
            reports.append(self._parse_coverage_report(coverage_path))

        if docs_path and docs_path.exists():
            reports.append(self._parse_docs_report(docs_path))

        if sonarqube_path and sonarqube_path.exists():
            reports.append(self._parse_sonarqube_report(sonarqube_path))

        # Calculate overall metrics
        metrics = self._calculate_metrics(reports)

        return reports, metrics

    def _parse_context_report(self, path: Path) -> AgentReport:
        """Parse context agent report."""
        content = path.read_text(encoding="utf-8")
        return AgentReport(
            agent_name="Context Agent",
            report_path=path,
            issues_count=0,  # Context agent doesn't report issues
            summary="SBOM and context snapshot generated",
            severity_breakdown={},
        )

    def _parse_security_report(self, path: Path) -> AgentReport:
        """Parse security agent report."""
        content = path.read_text(encoding="utf-8")
        issues_count = self._extract_issues_count(content, "Total Issues Found:")
        breakdown = self._extract_severity_breakdown(content, ["critical", "high", "medium", "low"])

        return AgentReport(
            agent_name="Security Agent",
            report_path=path,
            issues_count=issues_count,
            summary=self._extract_summary_section(content),
            severity_breakdown=breakdown,
        )

    def _parse_quality_report(self, path: Path) -> AgentReport:
        """Parse quality agent report."""
        content = path.read_text(encoding="utf-8")
        issues_count = self._extract_issues_count(content, "Total Issues Found:")
        breakdown = self._extract_severity_breakdown(content, ["error", "warning", "info"])

        return AgentReport(
            agent_name="Code Quality Agent",
            report_path=path,
            issues_count=issues_count,
            summary=self._extract_summary_section(content),
            severity_breakdown=breakdown,
        )

    def _parse_coverage_report(self, path: Path) -> AgentReport:
        """Parse coverage agent report."""
        content = path.read_text(encoding="utf-8")
        issues_count = self._extract_issues_count(content, "Total Issues:")
        coverage = self._extract_coverage_percentage(content)

        return AgentReport(
            agent_name="Test Coverage Agent",
            report_path=path,
            issues_count=issues_count,
            summary=f"Overall coverage: {coverage:.1f}%" if coverage else "Coverage analysis completed",
            severity_breakdown={},
        )

    def _parse_docs_report(self, path: Path) -> AgentReport:
        """Parse documentation agent report."""
        content = path.read_text(encoding="utf-8")
        issues_count = self._extract_issues_count(content, "Total Issues:")
        breakdown = self._extract_severity_breakdown(content, ["error", "warning", "info"])

        return AgentReport(
            agent_name="Documentation Agent",
            report_path=path,
            issues_count=issues_count,
            summary=self._extract_summary_section(content),
            severity_breakdown=breakdown,
        )

    def _parse_sonarqube_report(self, path: Path) -> AgentReport:
        """Parse SonarQube agent report."""
        content = path.read_text(encoding="utf-8")
        issues_count = self._extract_issues_count(content, "Total Findings:")
        breakdown = self._extract_severity_breakdown(content, ["blocker", "critical", "major", "minor", "info"])

        return AgentReport(
            agent_name="SonarQube Agent",
            report_path=path,
            issues_count=issues_count,
            summary=self._extract_summary_section(content),
            severity_breakdown=breakdown,
        )

    def _extract_issues_count(self, content: str, pattern: str) -> int:
        """Extract issue count from report."""
        match = re.search(rf"{re.escape(pattern)}\s*(\d+)", content)
        return int(match.group(1)) if match else 0

    def _extract_severity_breakdown(self, content: str, severities: List[str]) -> Dict[str, int]:
        """Extract severity breakdown from report."""
        breakdown = {}
        for severity in severities:
            pattern = rf"{severity.capitalize()}:\s*(\d+)"
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                breakdown[severity] = int(match.group(1))
        return breakdown

    def _extract_summary_section(self, content: str) -> str:
        """Extract summary section from report."""
        match = re.search(r"## Executive Summary\n\n(.*?)\n\n", content, re.DOTALL)
        if match:
            summary = match.group(1)
            # Clean up markdown formatting
            summary = re.sub(r"\*\*([^*]+)\*\*", r"\1", summary)
            summary = summary.strip()[:200]  # Limit length
            return summary + "..." if len(summary) == 200 else summary
        return "Summary not available"

    def _extract_coverage_percentage(self, content: str) -> Optional[float]:
        """Extract coverage percentage from report."""
        match = re.search(r"Overall Coverage[:\s]+(\d+\.?\d*)%", content, re.IGNORECASE)
        return float(match.group(1)) if match else None

    def _calculate_metrics(self, reports: List[AgentReport]) -> SummaryMetrics:
        """Calculate overall summary metrics."""
        total_issues = sum(r.issues_count for r in reports)
        critical_issues = sum(r.severity_breakdown.get("critical", 0) for r in reports)
        high_issues = sum(r.severity_breakdown.get("high", 0) for r in reports)
        medium_issues = sum(r.severity_breakdown.get("medium", 0) for r in reports)
        low_issues = sum(r.severity_breakdown.get("low", 0) + r.severity_breakdown.get("info", 0) for r in reports)

        # Calculate scores (simplified - would be more sophisticated in production)
        security_report = next((r for r in reports if r.agent_name == "Security Agent"), None)
        security_score = 100.0 - (critical_issues * 20) - (high_issues * 10) if security_report else 100.0

        quality_report = next((r for r in reports if r.agent_name == "Code Quality Agent"), None)
        quality_score = 100.0 - (quality_report.issues_count * 2) if quality_report else 100.0

        coverage_report = next((r for r in reports if r.agent_name == "Test Coverage Agent"), None)
        coverage_text = coverage_report.summary if coverage_report else ""
        coverage_match = re.search(r"(\d+\.?\d*)%", coverage_text)
        coverage_score = float(coverage_match.group(1)) if coverage_match else 0.0

        docs_report = next((r for r in reports if r.agent_name == "Documentation Agent"), None)
        docs_score = 100.0 - (docs_report.issues_count * 5) if docs_report else 100.0

        return SummaryMetrics(
            total_issues=total_issues,
            critical_issues=critical_issues,
            high_issues=high_issues,
            medium_issues=medium_issues,
            low_issues=low_issues,
            security_score=max(0.0, min(100.0, security_score)),
            quality_score=max(0.0, min(100.0, quality_score)),
            coverage_score=max(0.0, min(100.0, coverage_score)),
            documentation_score=max(0.0, min(100.0, docs_score)),
        )

