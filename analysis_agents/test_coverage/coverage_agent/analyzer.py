"""Test coverage analyzer."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Set


@dataclass
class CoverageIssue:
    """Represents a test coverage issue."""

    severity: str
    category: str
    title: str
    description: str
    file_path: str
    line_number: Optional[int]
    recommendation: str


@dataclass
class CoverageMetrics:
    """Coverage metrics for a file or module."""

    file_path: str
    total_lines: int
    covered_lines: int
    coverage_percentage: float
    functions: int
    covered_functions: int
    classes: int
    covered_classes: int


class CoverageAnalyzer:
    """Analyzes test coverage for Python repositories."""

    def __init__(self, repo_path: Path | str, threshold: float = 80.0):
        self.repo_path = Path(repo_path).expanduser().resolve()
        self.threshold = threshold
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    def analyze(self, context_path: Optional[Path] = None) -> tuple[List[CoverageIssue], List[CoverageMetrics], float]:
        """Analyze test coverage."""
        issues: List[CoverageIssue] = []
        metrics: List[CoverageMetrics] = []

        # Find source files
        source_files = self._find_source_files()
        test_files = self._find_test_files()

        # Analyze each source file
        for source_file in source_files:
            file_issues, file_metrics = self._analyze_file(source_file, test_files)
            issues.extend(file_issues)
            if file_metrics:
                metrics.append(file_metrics)

        # Calculate overall coverage
        overall_coverage = self._calculate_overall_coverage(metrics)

        return issues, metrics, overall_coverage

    def _find_source_files(self) -> List[Path]:
        """Find all Python source files."""
        source_files = []
        exclude_dirs = {".git", "__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "env", "tests", "test", "_tests"}

        for py_file in self.repo_path.rglob("*.py"):
            if any(excluded in py_file.parts for excluded in exclude_dirs):
                continue
            # Skip test files
            if "test_" in py_file.name or "_test" in py_file.name:
                continue
            source_files.append(py_file)

        return source_files

    def _find_test_files(self) -> Set[str]:
        """Find all test files and extract what they test."""
        test_files = set()
        exclude_dirs = {".git", "__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "env"}

        for py_file in self.repo_path.rglob("*.py"):
            if any(excluded in py_file.parts for excluded in exclude_dirs):
                continue
            if "test_" in py_file.name or "_test" in py_file.name or py_file.parent.name in {"tests", "test"}:
                test_files.add(str(py_file.relative_to(self.repo_path)))

        return test_files

    def _analyze_file(self, source_file: Path, test_files: Set[str]) -> tuple[List[CoverageIssue], Optional[CoverageMetrics]]:
        """Analyze coverage for a single file."""
        issues: List[CoverageIssue] = []

        try:
            content = source_file.read_text(encoding="utf-8")
            tree = ast.parse(content)
        except Exception:
            return issues, None

        relative_path = str(source_file.relative_to(self.repo_path))

        # Simple heuristic: check if there's a corresponding test file
        has_test = self._has_test_file(relative_path, test_files)

        # Count functions and classes
        functions = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

        # Count lines (excluding comments and empty lines)
        lines = [line for line in content.splitlines() if line.strip() and not line.strip().startswith("#")]
        total_lines = len(lines)

        # Estimate coverage (simplified - in real implementation, use coverage.py)
        if has_test:
            # Assume some coverage if test exists
            estimated_coverage = 70.0  # Placeholder
            covered_lines = int(total_lines * estimated_coverage / 100)
        else:
            estimated_coverage = 0.0
            covered_lines = 0
            issues.append(CoverageIssue(
                severity="warning",
                category="Missing Tests",
                title=f"No test file found for {relative_path}",
                description=f"Source file '{relative_path}' does not appear to have corresponding test coverage",
                file_path=relative_path,
                line_number=None,
                recommendation=f"Create test file for '{relative_path}'",
            ))

        # Check for uncovered functions
        uncovered_functions = []
        for func in functions:
            if func.name.startswith("_"):
                continue  # Skip private methods
            if not has_test:
                uncovered_functions.append(func.name)

        if uncovered_functions:
            issues.append(CoverageIssue(
                severity="info",
                category="Function Coverage",
                title=f"Functions in {relative_path} may not be tested",
                description=f"Functions without test coverage: {', '.join(uncovered_functions[:5])}",
                file_path=relative_path,
                line_number=None,
                recommendation="Add unit tests for these functions",
            ))

        metrics = CoverageMetrics(
            file_path=relative_path,
            total_lines=total_lines,
            covered_lines=covered_lines,
            coverage_percentage=estimated_coverage,
            functions=len(functions),
            covered_functions=len(functions) if has_test else 0,
            classes=len(classes),
            covered_classes=len(classes) if has_test else 0,
        )

        # Check if below threshold
        if estimated_coverage < self.threshold:
            issues.append(CoverageIssue(
                severity="warning" if estimated_coverage > 50 else "error",
                category="Low Coverage",
                title=f"Coverage below threshold: {relative_path}",
                description=f"Estimated coverage: {estimated_coverage:.1f}% (threshold: {self.threshold}%)",
                file_path=relative_path,
                line_number=None,
                recommendation=f"Increase test coverage to at least {self.threshold}%",
            ))

        return issues, metrics

    def _has_test_file(self, source_path: str, test_files: Set[str]) -> bool:
        """Check if a test file exists for the source file."""
        # Simple heuristic: check for test_*.py or *_test.py files
        base_name = Path(source_path).stem
        module_name = Path(source_path).stem

        for test_file in test_files:
            if f"test_{module_name}" in test_file or f"{module_name}_test" in test_file:
                return True
            # Also check by directory structure
            if "test" in Path(test_file).parent.parts:
                return True

        return False

    def _calculate_overall_coverage(self, metrics: List[CoverageMetrics]) -> float:
        """Calculate overall coverage percentage."""
        if not metrics:
            return 0.0

        total_lines = sum(m.total_lines for m in metrics)
        covered_lines = sum(m.covered_lines for m in metrics)

        if total_lines == 0:
            return 0.0

        return (covered_lines / total_lines) * 100.0

