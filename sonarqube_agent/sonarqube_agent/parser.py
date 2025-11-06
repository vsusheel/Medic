"""Parser for SonarQube CSV findings."""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Dict

# Add shared module to path for context agent integration
_shared_path = Path(__file__).parent.parent.parent / "analysis_agents" / "_shared"
if str(_shared_path) not in sys.path:
    sys.path.insert(0, str(_shared_path))

try:
    from context_parser import ContextParser, ParsedContext
except ImportError:
    ContextParser = None  # type: ignore
    ParsedContext = None  # type: ignore


@dataclass
class SonarQubeFinding:
    """Represents a single SonarQube finding."""

    rule_key: str
    rule_name: str
    severity: str  # BLOCKER, CRITICAL, MAJOR, MINOR, INFO
    message: str
    file_path: str
    line_number: Optional[int]
    effort: Optional[str]
    type: str  # BUG, VULNERABILITY, CODE_SMELL
    status: Optional[str]  # OPEN, CLOSED, CONFIRMED, etc.
    author: Optional[str]
    creation_date: Optional[str]
    update_date: Optional[str]


@dataclass
class SonarQubeMetrics:
    """Aggregated metrics from SonarQube findings."""

    total_findings: int
    by_severity: Dict[str, int]
    by_type: Dict[str, int]
    files_affected: int
    blocker_count: int
    critical_count: int
    major_count: int
    minor_count: int
    info_count: int


class SonarQubeParser:
    """Parser for SonarQube CSV export files."""

    # Common SonarQube CSV column names (may vary by SonarQube version)
    COLUMN_MAPPINGS = {
        "Rule": ["Rule", "rule", "Rule Key", "rule_key"],
        "Severity": ["Severity", "severity", "Severity Level", "severity_level"],
        "Message": ["Message", "message", "Description", "description"],
        "File": ["File", "file", "File Path", "file_path", "Component", "component"],
        "Line": ["Line", "line", "Line Number", "line_number", "Start Line", "start_line"],
        "Effort": ["Effort", "effort", "Debt", "debt"],
        "Type": ["Type", "type", "Issue Type", "issue_type"],
        "Status": ["Status", "status", "Resolution", "resolution"],
        "Author": ["Author", "author", "Assignee", "assignee"],
        "Creation Date": ["Creation Date", "creation_date", "Created", "created"],
        "Update Date": ["Update Date", "update_date", "Updated", "updated"],
    }

    def __init__(self, csv_path: Path | str, repo_path: Optional[Path | str] = None):
        self.csv_path = Path(csv_path).expanduser().resolve()
        if not self.csv_path.exists():
            raise FileNotFoundError(f"SonarQube CSV file not found: {self.csv_path}")
        
        self.repo_path = Path(repo_path).expanduser().resolve() if repo_path else None
        if self.repo_path and not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    def parse(self, context_path: Optional[Path] = None) -> tuple[List[SonarQubeFinding], SonarQubeMetrics]:
        """Parse SonarQube CSV file and return findings and metrics."""
        findings: List[SonarQubeFinding] = []
        
        try:
            with self.csv_path.open("r", encoding="utf-8") as f:
                # Try to detect delimiter
                sample = f.read(1024)
                f.seek(0)
                sniffer = csv.Sniffer()
                delimiter = sniffer.sniff(sample).delimiter
                
                reader = csv.DictReader(f, delimiter=delimiter)
                
                # Map column names
                column_map = self._map_columns(reader.fieldnames or [])
                
                for row in reader:
                    finding = self._parse_row(row, column_map)
                    if finding:
                        findings.append(finding)
                        
        except Exception as e:
            raise ValueError(f"Error parsing SonarQube CSV: {e}")

        # Normalize file paths if repo_path is provided
        if self.repo_path:
            findings = self._normalize_paths(findings)
        
        # If context is provided, enhance findings with context information
        if context_path and ContextParser:
            findings = self._enhance_with_context(findings, context_path)

        metrics = self._calculate_metrics(findings)
        
        return findings, metrics

    def _map_columns(self, fieldnames: List[str]) -> Dict[str, str]:
        """Map CSV column names to standard field names."""
        column_map = {}
        
        for standard_name, possible_names in self.COLUMN_MAPPINGS.items():
            for fieldname in fieldnames:
                if fieldname in possible_names:
                    column_map[standard_name] = fieldname
                    break
        
        return column_map

    def _parse_row(self, row: Dict[str, str], column_map: Dict[str, str]) -> Optional[SonarQubeFinding]:
        """Parse a single CSV row into a SonarQubeFinding."""
        try:
            rule_key = row.get(column_map.get("Rule", ""), "").strip()
            rule_name = rule_key  # Try to extract rule name if available
            if ":" in rule_key:
                rule_name = rule_key.split(":")[-1]
            
            severity = row.get(column_map.get("Severity", ""), "INFO").strip().upper()
            message = row.get(column_map.get("Message", ""), "").strip()
            file_path = row.get(column_map.get("File", ""), "").strip()
            
            line_str = row.get(column_map.get("Line", ""), "").strip()
            line_number = int(line_str) if line_str and line_str.isdigit() else None
            
            effort = row.get(column_map.get("Effort", ""), "").strip() or None
            type_str = row.get(column_map.get("Type", ""), "").strip() or "CODE_SMELL"
            status = row.get(column_map.get("Status", ""), "").strip() or None
            author = row.get(column_map.get("Author", ""), "").strip() or None
            creation_date = row.get(column_map.get("Creation Date", ""), "").strip() or None
            update_date = row.get(column_map.get("Update Date", ""), "").strip() or None
            
            if not rule_key or not file_path:
                return None
            
            return SonarQubeFinding(
                rule_key=rule_key,
                rule_name=rule_name,
                severity=severity,
                message=message,
                file_path=file_path,
                line_number=line_number,
                effort=effort,
                type=type_str,
                status=status,
                author=author,
                creation_date=creation_date,
                update_date=update_date,
            )
        except Exception:
            return None

    def _normalize_paths(self, findings: List[SonarQubeFinding]) -> List[SonarQubeFinding]:
        """Normalize file paths relative to repository root."""
        normalized = []
        
        for finding in findings:
            file_path = Path(finding.file_path)
            
            # Try to make path relative to repo
            if self.repo_path and file_path.is_absolute():
                try:
                    relative_path = file_path.relative_to(self.repo_path)
                    finding.file_path = str(relative_path)
                except ValueError:
                    # Path is outside repo, keep as is
                    pass
            elif not file_path.is_absolute() and self.repo_path:
                # Already relative, but ensure it exists
                full_path = self.repo_path / file_path
                if full_path.exists():
                    finding.file_path = str(file_path)
            
            normalized.append(finding)
        
        return normalized

    def _enhance_with_context(self, findings: List[SonarQubeFinding], context_path: Path) -> List[SonarQubeFinding]:
        """Enhance findings with context from context agent output."""
        try:
            parser = ContextParser(context_path)
            context = parser.parse()
            
            # Match findings with files from context
            context_files = {f.path for f in context.files}
            
            for finding in findings:
                # Verify file exists in context
                if finding.file_path not in context_files:
                    # Try to find matching file
                    for ctx_file in context.files:
                        if ctx_file.path.endswith(finding.file_path) or finding.file_path.endswith(ctx_file.path):
                            finding.file_path = ctx_file.path
                            break
        except Exception:
            pass  # If enhancement fails, return findings as-is
        
        return findings

    def _calculate_metrics(self, findings: List[SonarQubeFinding]) -> SonarQubeMetrics:
        """Calculate aggregated metrics from findings."""
        by_severity: Dict[str, int] = {}
        by_type: Dict[str, int] = {}
        files_affected = len(set(f.file_path for f in findings))
        
        for finding in findings:
            severity = finding.severity.upper()
            by_severity[severity] = by_severity.get(severity, 0) + 1
            
            issue_type = finding.type.upper()
            by_type[issue_type] = by_type.get(issue_type, 0) + 1
        
        return SonarQubeMetrics(
            total_findings=len(findings),
            by_severity=by_severity,
            by_type=by_type,
            files_affected=files_affected,
            blocker_count=by_severity.get("BLOCKER", 0),
            critical_count=by_severity.get("CRITICAL", 0),
            major_count=by_severity.get("MAJOR", 0),
            minor_count=by_severity.get("MINOR", 0),
            info_count=by_severity.get("INFO", 0),
        )

    def get_findings_by_severity(self, findings: List[SonarQubeFinding], severity: str) -> List[SonarQubeFinding]:
        """Filter findings by severity."""
        return [f for f in findings if f.severity.upper() == severity.upper()]

    def get_findings_by_file(self, findings: List[SonarQubeFinding], file_path: str) -> List[SonarQubeFinding]:
        """Get all findings for a specific file."""
        return [f for f in findings if f.file_path == file_path]

    def get_findings_by_type(self, findings: List[SonarQubeFinding], issue_type: str) -> List[SonarQubeFinding]:
        """Filter findings by issue type."""
        return [f for f in findings if f.type.upper() == issue_type.upper()]

