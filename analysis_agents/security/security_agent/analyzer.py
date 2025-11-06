"""Security vulnerability analyzer."""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

# Add shared module to path
_shared_path = Path(__file__).parent.parent.parent / "_shared"
if str(_shared_path) not in sys.path:
    sys.path.insert(0, str(_shared_path))

try:
    from context_parser import ContextParser, ParsedComponent
except ImportError:
    ContextParser = None  # type: ignore
    ParsedComponent = None  # type: ignore


@dataclass
class SecurityIssue:
    """Represents a security vulnerability or issue."""

    severity: str  # low, medium, high, critical
    category: str
    title: str
    description: str
    file_path: str
    line_number: Optional[int]
    recommendation: str
    references: List[str]


class SecurityAnalyzer:
    """Analyzes Python code for security vulnerabilities."""

    SECRET_PATTERNS = [
        (r"(?i)(api[_-]?key|apikey)\s*[=:]\s*['\"]([^'\"]+)['\"]", "API Key"),
        (r"(?i)(secret[_-]?key|secretkey)\s*[=:]\s*['\"]([^'\"]+)['\"]", "Secret Key"),
        (r"(?i)(password|pwd)\s*[=:]\s*['\"]([^'\"]+)['\"]", "Password"),
        (r"(?i)(token)\s*[=:]\s*['\"]([^'\"]+)['\"]", "Token"),
        (r"sk-[a-zA-Z0-9]{32,}", "OpenAI API Key"),
        (r"ghp_[a-zA-Z0-9]{36}", "GitHub Personal Access Token"),
        (r"xoxb-[0-9]{11}-[0-9]{11}-[a-zA-Z0-9]{24}", "Slack Bot Token"),
    ]

    INSECURE_FUNCTIONS = {
        "eval": "Use of eval() can execute arbitrary code",
        "exec": "Use of exec() can execute arbitrary code",
        "compile": "Use of compile() with untrusted input is dangerous",
        "__import__": "Dynamic imports can be a security risk",
        "pickle.loads": "Unpickling untrusted data can execute arbitrary code",
        "pickle.load": "Unpickling untrusted data can execute arbitrary code",
        "yaml.load": "yaml.load() can execute arbitrary code, use yaml.safe_load()",
        "subprocess.call": "Use subprocess.run() with explicit arguments",
        "os.system": "Use subprocess.run() instead for better security",
        "shell=True": "shell=True in subprocess can be a security risk",
    }

    def __init__(self, repo_path: Path | str):
        self.repo_path = Path(repo_path).expanduser().resolve()
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    def analyze(self, context_path: Optional[Path] = None) -> List[SecurityIssue]:
        """Analyze repository for security issues."""
        issues: List[SecurityIssue] = []

        # Analyze Python files
        for py_file in self._find_python_files():
            issues.extend(self._analyze_file(py_file))

        # Check for hardcoded secrets
        issues.extend(self._check_secrets())

        # Check dependencies
        if context_path and context_path.exists():
            issues.extend(self._check_dependencies(context_path))

        return sorted(issues, key=lambda x: self._severity_score(x.severity), reverse=True)

    def _find_python_files(self) -> List[Path]:
        """Find all Python files in the repository."""
        python_files = []
        exclude_dirs = {".git", "__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "env"}
        
        for root, dirs, files in self.repo_path.rglob("*.py"):
            # Skip excluded directories
            if any(excluded in root.parts for excluded in exclude_dirs):
                continue
            python_files.append(root)
        
        return python_files

    def _analyze_file(self, file_path: Path) -> List[SecurityIssue]:
        """Analyze a single Python file for security issues."""
        issues: List[SecurityIssue] = []
        
        try:
            content = file_path.read_text(encoding="utf-8")
            tree = ast.parse(content)
        except SyntaxError:
            return issues
        except Exception:
            return issues

        relative_path = str(file_path.relative_to(self.repo_path))

        # Check for insecure function usage
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func_name = self._get_function_name(node.func)
                if func_name in self.INSECURE_FUNCTIONS:
                    issues.append(SecurityIssue(
                        severity="high",
                        category="Insecure Function Usage",
                        title=f"Use of insecure function: {func_name}",
                        description=self.INSECURE_FUNCTIONS[func_name],
                        file_path=relative_path,
                        line_number=node.lineno,
                        recommendation=f"Review and replace {func_name} with a safer alternative",
                        references=["https://owasp.org/www-community/vulnerabilities/Code_Injection"]
                    ))

        # Check for shell injection patterns
        if "shell=True" in content or "shell=" in content:
            for line_num, line in enumerate(content.splitlines(), 1):
                if "shell=True" in line or re.search(r"shell\s*=\s*True", line):
                    issues.append(SecurityIssue(
                        severity="medium",
                        category="Command Injection",
                        title="Potential shell injection vulnerability",
                        description="Using shell=True in subprocess calls can be dangerous",
                        file_path=relative_path,
                        line_number=line_num,
                        recommendation="Use subprocess.run() with explicit argument lists instead of shell=True",
                        references=["https://owasp.org/www-community/attacks/Command_Injection"]
                    ))

        # Check for SQL injection patterns
        if re.search(r"(execute|executemany|query)\s*\([^)]*\+|%", content):
            issues.append(SecurityIssue(
                severity="high",
                category="SQL Injection",
                title="Potential SQL injection vulnerability",
                description="String concatenation in SQL queries can lead to SQL injection",
                file_path=relative_path,
                line_number=None,
                recommendation="Use parameterized queries instead of string concatenation",
                references=["https://owasp.org/www-community/attacks/SQL_Injection"]
            ))

        return issues

    def _get_function_name(self, node: ast.AST) -> str:
        """Extract function name from AST node."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_function_name(node.value)}.{node.attr}"
        return ""

    def _check_secrets(self) -> List[SecurityIssue]:
        """Check for hardcoded secrets in files."""
        issues: List[SecurityIssue] = []
        exclude_dirs = {".git", "__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "env"}

        for file_path in self.repo_path.rglob("*"):
            if file_path.is_dir() or any(excluded in file_path.parts for excluded in exclude_dirs):
                continue
            
            if file_path.suffix not in {".py", ".yml", ".yaml", ".env", ".conf", ".config"}:
                continue

            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            relative_path = str(file_path.relative_to(self.repo_path))

            for pattern, secret_type in self.SECRET_PATTERNS:
                matches = re.finditer(pattern, content)
                for match in matches:
                    line_num = content[:match.start()].count("\n") + 1
                    issues.append(SecurityIssue(
                        severity="critical",
                        category="Hardcoded Secret",
                        title=f"Potential hardcoded {secret_type}",
                        description=f"Found what appears to be a hardcoded {secret_type} in the code",
                        file_path=relative_path,
                        line_number=line_num,
                        recommendation=f"Move {secret_type.lower()} to environment variables or a secrets manager",
                        references=["https://owasp.org/www-community/vulnerabilities/Use_of_hard-coded_cryptographic_key"]
                    ))

        return issues

    def _check_dependencies(self, context_path: Path) -> List[SecurityIssue]:
        """Check dependencies from SBOM for known vulnerabilities."""
        issues: List[SecurityIssue] = []
        
        if ContextParser is None:
            return issues
        
        try:
            parser = ContextParser(context_path)
            context = parser.parse()
            
            # Analyze SBOM components
            if context.components:
                # Check for components with unspecified versions
                for component in context.components:
                    if component.version == "_unspecified_":
                        issues.append(SecurityIssue(
                            severity="medium",
                            category="Dependency Version",
                            title=f"Unspecified version for dependency: {component.name}",
                            description=f"Dependency '{component.name}' does not have a version constraint specified",
                            file_path=component.source,
                            line_number=None,
                            recommendation=f"Pin version for '{component.name}' to avoid unexpected updates",
                            references=["https://pip.pypa.io/en/stable/topics/dependency-resolution/"]
                        ))
                
                # Check for known vulnerable packages (placeholder - would integrate with vulnerability DB)
                vulnerable_packages = self._get_known_vulnerable_packages()
                for component in context.components:
                    if component.name.lower() in vulnerable_packages:
                        issues.append(SecurityIssue(
                            severity="high",
                            category="Vulnerable Dependency",
                            title=f"Known vulnerable package: {component.name}",
                            description=f"Package '{component.name}' may have known vulnerabilities",
                            file_path=component.source,
                            line_number=None,
                            recommendation=f"Update or replace '{component.name}' to a secure version",
                            references=["https://github.com/pyupio/safety", "https://github.com/pypa/pip-audit"]
                        ))
                
                # General recommendation for dependency scanning
                if len(context.components) > 0:
                    issues.append(SecurityIssue(
                        severity="info",
                        category="Dependency Scanning",
                        title="Dependency vulnerability scanning recommended",
                        description=f"Repository has {len(context.components)} dependencies - consider automated vulnerability scanning",
                        file_path=str(context_path),
                        line_number=None,
                        recommendation="Use tools like safety, pip-audit, or GitHub Dependabot to check for known vulnerabilities",
                        references=["https://github.com/pyupio/safety", "https://github.com/pypa/pip-audit"]
                    ))
        except Exception:
            pass

        return issues

    def _get_known_vulnerable_packages(self) -> List[str]:
        """Get list of known vulnerable packages (placeholder - would query vulnerability DB)."""
        # In production, this would query a vulnerability database
        # For now, return a small list of commonly vulnerable packages
        return [
            "urllib3",  # Example - check for specific vulnerable versions
            "requests",  # Example
        ]

    def _severity_score(self, severity: str) -> int:
        """Convert severity to numeric score for sorting."""
        scores = {"critical": 4, "high": 3, "medium": 2, "low": 1}
        return scores.get(severity.lower(), 0)

