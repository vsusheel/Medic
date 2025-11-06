"""Documentation analyzer."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class DocumentationIssue:
    """Represents a documentation issue."""

    severity: str
    category: str
    title: str
    description: str
    file_path: str
    line_number: Optional[int]
    recommendation: str


@dataclass
class DocumentationMetrics:
    """Documentation metrics for a file."""

    file_path: str
    has_docstring: bool
    functions: int
    documented_functions: int
    classes: int
    documented_classes: int
    public_functions: int
    documented_public_functions: int
    documentation_coverage: float


class DocumentationAnalyzer:
    """Analyzes documentation completeness for Python repositories."""

    def __init__(self, repo_path: Path | str, check_readme: bool = True):
        self.repo_path = Path(repo_path).expanduser().resolve()
        self.check_readme = check_readme
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    def analyze(self, context_path: Optional[Path] = None) -> tuple[List[DocumentationIssue], List[DocumentationMetrics]]:
        """Analyze documentation."""
        issues: List[DocumentationIssue] = []
        metrics: List[DocumentationMetrics] = []

        # Analyze Python files
        for py_file in self._find_python_files():
            file_issues, file_metrics = self._analyze_file(py_file)
            issues.extend(file_issues)
            metrics.append(file_metrics)

        # Check README
        if self.check_readme:
            issues.extend(self._check_readme())

        return issues, metrics

    def _find_python_files(self) -> List[Path]:
        """Find all Python files."""
        python_files = []
        exclude_dirs = {".git", "__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "env", "tests", "test"}

        for py_file in self.repo_path.rglob("*.py"):
            if any(excluded in py_file.parts for excluded in exclude_dirs):
                continue
            python_files.append(py_file)

        return python_files

    def _analyze_file(self, file_path: Path) -> tuple[List[DocumentationIssue], DocumentationMetrics]:
        """Analyze documentation for a single file."""
        issues: List[DocumentationIssue] = []

        try:
            content = file_path.read_text(encoding="utf-8")
            tree = ast.parse(content)
        except Exception:
            return issues, DocumentationMetrics(
                file_path=str(file_path.relative_to(self.repo_path)),
                has_docstring=False,
                functions=0,
                documented_functions=0,
                classes=0,
                documented_classes=0,
                public_functions=0,
                documented_public_functions=0,
                documentation_coverage=0.0,
            )

        relative_path = str(file_path.relative_to(self.repo_path))

        # Check module docstring
        module_docstring = ast.get_docstring(tree, clean=True)
        has_docstring = module_docstring is not None and len(module_docstring.strip()) > 0

        if not has_docstring:
            issues.append(DocumentationIssue(
                severity="info",
                category="Module Documentation",
                title=f"Missing module docstring: {relative_path}",
                description=f"Module '{relative_path}' does not have a docstring",
                file_path=relative_path,
                line_number=1,
                recommendation="Add a module-level docstring describing the module's purpose",
            ))

        # Analyze functions
        functions = []
        documented_functions = []
        public_functions = []
        documented_public_functions = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(node)
                docstring = ast.get_docstring(node, clean=True)
                is_public = not node.name.startswith("_") or node.name.startswith("__") and node.name.endswith("__")

                if docstring and len(docstring.strip()) > 0:
                    documented_functions.append(node)
                    if is_public:
                        documented_public_functions.append(node)
                else:
                    if is_public:
                        public_functions.append(node)
                        issues.append(DocumentationIssue(
                            severity="warning" if is_public else "info",
                            category="Function Documentation",
                            title=f"Missing docstring: {node.name}",
                            description=f"Function '{node.name}' in '{relative_path}' does not have a docstring",
                            file_path=relative_path,
                            line_number=node.lineno,
                            recommendation="Add a docstring describing the function's purpose, parameters, and return value",
                        ))

        # Analyze classes
        classes = []
        documented_classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                classes.append(node)
                docstring = ast.get_docstring(node, clean=True)
                if docstring and len(docstring.strip()) > 0:
                    documented_classes.append(node)
                else:
                    issues.append(DocumentationIssue(
                        severity="warning",
                        category="Class Documentation",
                        title=f"Missing docstring: {node.name}",
                        description=f"Class '{node.name}' in '{relative_path}' does not have a docstring",
                        file_path=relative_path,
                        line_number=node.lineno,
                        recommendation="Add a docstring describing the class's purpose and usage",
                    ))

        # Calculate coverage
        total_doc_items = len(public_functions) + len(classes)
        documented_items = len(documented_public_functions) + len(documented_classes)
        coverage = (documented_items / total_doc_items * 100.0) if total_doc_items > 0 else 100.0

        metrics = DocumentationMetrics(
            file_path=relative_path,
            has_docstring=has_docstring,
            functions=len(functions),
            documented_functions=len(documented_functions),
            classes=len(classes),
            documented_classes=len(documented_classes),
            public_functions=len(public_functions),
            documented_public_functions=len(documented_public_functions),
            documentation_coverage=coverage,
        )

        return issues, metrics

    def _check_readme(self) -> List[DocumentationIssue]:
        """Check README file quality."""
        issues: List[DocumentationIssue] = []

        readme_path = self.repo_path / "README.md"
        if not readme_path.exists():
            issues.append(DocumentationIssue(
                severity="error",
                category="README",
                title="Missing README.md",
                description="Repository does not have a README.md file",
                file_path="README.md",
                line_number=None,
                recommendation="Create a README.md file with project description, installation, and usage instructions",
            ))
            return issues

        try:
            content = readme_path.read_text(encoding="utf-8")
        except Exception:
            return issues

        # Check README quality
        required_sections = ["description", "installation", "usage"]
        content_lower = content.lower()

        for section in required_sections:
            if section not in content_lower:
                issues.append(DocumentationIssue(
                    severity="warning",
                    category="README Quality",
                    title=f"Missing README section: {section}",
                    description=f"README.md does not appear to have a '{section}' section",
                    file_path="README.md",
                    line_number=None,
                    recommendation=f"Add a '{section}' section to the README",
                ))

        # Check length
        if len(content) < 200:
            issues.append(DocumentationIssue(
                severity="info",
                category="README Quality",
                title="README may be too brief",
                description=f"README.md is only {len(content)} characters long",
                file_path="README.md",
                line_number=None,
                recommendation="Consider adding more detail about installation, usage, and examples",
            ))

        return issues

