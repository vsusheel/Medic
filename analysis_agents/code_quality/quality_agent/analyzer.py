"""Code quality and complexity analyzer."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class QualityIssue:
    """Represents a code quality issue."""

    severity: str  # info, warning, error
    category: str
    title: str
    description: str
    file_path: str
    line_number: Optional[int]
    recommendation: str
    complexity: Optional[int] = None


@dataclass
class FileMetrics:
    """Code metrics for a file."""

    file_path: str
    lines_of_code: int
    complexity: int
    max_complexity: int
    functions: int
    classes: int
    maintainability_index: float


class QualityAnalyzer:
    """Analyzes Python code for quality issues."""

    def __init__(self, repo_path: Path | str, complexity_threshold: int = 10):
        self.repo_path = Path(repo_path).expanduser().resolve()
        self.complexity_threshold = complexity_threshold
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    def analyze(self, context_path: Optional[Path] = None) -> tuple[List[QualityIssue], List[FileMetrics]]:
        """Analyze repository for quality issues."""
        issues: List[QualityIssue] = []
        metrics: List[FileMetrics] = []

        for py_file in self._find_python_files():
            file_issues, file_metrics = self._analyze_file(py_file)
            issues.extend(file_issues)
            metrics.append(file_metrics)

        return issues, metrics

    def _find_python_files(self) -> List[Path]:
        """Find all Python files in the repository."""
        python_files = []
        exclude_dirs = {".git", "__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "env", "tests", "test"}

        for py_file in self.repo_path.rglob("*.py"):
            if any(excluded in py_file.parts for excluded in exclude_dirs):
                continue
            python_files.append(py_file)

        return python_files

    def _analyze_file(self, file_path: Path) -> tuple[List[QualityIssue], FileMetrics]:
        """Analyze a single Python file."""
        issues: List[QualityIssue] = []

        try:
            content = file_path.read_text(encoding="utf-8")
            tree = ast.parse(content)
        except SyntaxError:
            return issues, FileMetrics(
                file_path=str(file_path.relative_to(self.repo_path)),
                lines_of_code=0,
                complexity=0,
                max_complexity=0,
                functions=0,
                classes=0,
                maintainability_index=0.0,
            )
        except Exception:
            return issues, FileMetrics(
                file_path=str(file_path.relative_to(self.repo_path)),
                lines_of_code=0,
                complexity=0,
                max_complexity=0,
                functions=0,
                classes=0,
                maintainability_index=0.0,
            )

        relative_path = str(file_path.relative_to(self.repo_path))
        lines_of_code = len([line for line in content.splitlines() if line.strip() and not line.strip().startswith("#")])

        # Calculate complexity
        complexity_visitor = ComplexityVisitor()
        complexity_visitor.visit(tree)
        total_complexity = complexity_visitor.complexity
        max_complexity = complexity_visitor.max_complexity

        # Count functions and classes
        functions = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)))
        classes = sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))

        # Check for high complexity functions
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_complexity = self._calculate_function_complexity(node)
                if func_complexity > self.complexity_threshold:
                    issues.append(QualityIssue(
                        severity="warning",
                        category="Complexity",
                        title=f"High cyclomatic complexity: {node.name}",
                        description=f"Function '{node.name}' has complexity {func_complexity} (threshold: {self.complexity_threshold})",
                        file_path=relative_path,
                        line_number=node.lineno,
                        recommendation=f"Consider refactoring '{node.name}' to reduce complexity",
                        complexity=func_complexity,
                    ))

        # Check for long functions
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_lines = node.end_lineno - node.lineno if hasattr(node, "end_lineno") else 0
                if func_lines > 100:
                    issues.append(QualityIssue(
                        severity="info",
                        category="Function Length",
                        title=f"Long function: {node.name}",
                        description=f"Function '{node.name}' is {func_lines} lines long",
                        file_path=relative_path,
                        line_number=node.lineno,
                        recommendation="Consider breaking down into smaller functions",
                    ))

        # Check for style issues
        issues.extend(self._check_style(content, relative_path))

        # Calculate maintainability index (simplified)
        maintainability_index = self._calculate_maintainability_index(
            lines_of_code, total_complexity, functions, classes
        )

        metrics = FileMetrics(
            file_path=relative_path,
            lines_of_code=lines_of_code,
            complexity=total_complexity,
            max_complexity=max_complexity,
            functions=functions,
            classes=classes,
            maintainability_index=maintainability_index,
        )

        return issues, metrics

    def _calculate_function_complexity(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity

        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, ast.Try):
                complexity += 1
            elif isinstance(child, (ast.And, ast.Or)):
                complexity += 1

        return complexity

    def _check_style(self, content: str, file_path: str) -> List[QualityIssue]:
        """Check for basic style issues."""
        issues: List[QualityIssue] = []
        lines = content.splitlines()

        # Check for long lines
        for line_num, line in enumerate(lines, 1):
            if len(line) > 100:
                issues.append(QualityIssue(
                    severity="info",
                    category="Style",
                    title="Line too long",
                    description=f"Line {line_num} exceeds 100 characters ({len(line)} chars)",
                    file_path=file_path,
                    line_number=line_num,
                    recommendation="Consider breaking into multiple lines",
                ))

        # Check for trailing whitespace
        for line_num, line in enumerate(lines, 1):
            if line.rstrip() != line and line.strip():
                issues.append(QualityIssue(
                    severity="info",
                    category="Style",
                    title="Trailing whitespace",
                    description=f"Line {line_num} has trailing whitespace",
                    file_path=file_path,
                    line_number=line_num,
                    recommendation="Remove trailing whitespace",
                ))

        return issues

    def _calculate_maintainability_index(self, loc: int, complexity: int, functions: int, classes: int) -> float:
        """Calculate simplified maintainability index (0-100 scale)."""
        if loc == 0:
            return 100.0

        # Simplified formula: lower is better
        avg_complexity = complexity / max(functions, 1)
        score = 100.0 - (avg_complexity * 2) - (loc / 100.0) - (functions / 10.0)
        return max(0.0, min(100.0, score))


class ComplexityVisitor(ast.NodeVisitor):
    """AST visitor to calculate complexity."""

    def __init__(self):
        self.complexity = 0
        self.max_complexity = 0

    def visit(self, node):
        if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.Try, ast.ExceptHandler)):
            self.complexity += 1
        elif isinstance(node, (ast.And, ast.Or)):
            self.complexity += 1

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            func_complexity = 1
            for child in ast.walk(node):
                if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                    func_complexity += 1
                elif isinstance(child, (ast.And, ast.Or)):
                    func_complexity += 1
            self.max_complexity = max(self.max_complexity, func_complexity)

        self.generic_visit(node)

