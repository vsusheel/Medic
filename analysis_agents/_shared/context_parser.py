"""Parser for context agent markdown output (SBOM format)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class ParsedComponent:
    """Parsed component from SBOM."""

    name: str
    version: str
    purl: str
    type: str
    source: str
    license: str


@dataclass
class ParsedFileInfo:
    """Parsed file information from manifest."""

    path: str
    size: int
    sha256: str
    chunks: int


@dataclass
class ParsedContext:
    """Parsed context from context agent markdown output."""

    repo_name: str
    root: Optional[str]
    python_version: Optional[str]
    components: List[ParsedComponent]
    dependencies: List[str]
    dependency_sources: List[str]
    files: List[ParsedFileInfo]
    project_metadata: Dict[str, str]


class ContextParser:
    """Parser for context agent markdown output."""

    def __init__(self, context_path: Path | str):
        self.context_path = Path(context_path)
        if not self.context_path.exists():
            raise FileNotFoundError(f"Context file not found: {self.context_path}")

    def parse(self) -> ParsedContext:
        """Parse the context markdown file."""
        content = self.context_path.read_text(encoding="utf-8")

        return ParsedContext(
            repo_name=self._extract_repo_name(content),
            root=self._extract_root(content),
            python_version=self._extract_python_version(content),
            components=self._extract_components(content),
            dependencies=self._extract_dependencies(content),
            dependency_sources=self._extract_dependency_sources(content),
            files=self._extract_files(content),
            project_metadata=self._extract_project_metadata(content),
        )

    def _extract_repo_name(self, content: str) -> str:
        """Extract repository name from title."""
        match = re.search(r"# Software Bill of Materials · (.+?)\n", content)
        return match.group(1) if match else "unknown"

    def _extract_root(self, content: str) -> Optional[str]:
        """Extract root path from overview."""
        match = re.search(r"- Root: `(.+?)`", content)
        return match.group(1) if match else None

    def _extract_python_version(self, content: str) -> Optional[str]:
        """Extract Python version from overview."""
        match = re.search(r"- Python version: (.+?)\n", content)
        return match.group(1) if match else None

    def _extract_components(self, content: str) -> List[ParsedComponent]:
        """Extract SBOM components table."""
        components = []
        
        # Find the components table
        table_start = content.find("### Components")
        if table_start == -1:
            return components

        table_section = content[table_start:]
        table_end = table_section.find("\n##", 1)
        if table_end != -1:
            table_section = table_section[:table_end]

        # Parse table rows
        # Format: | `name` | version | `purl` | type | `source` | license |
        pattern = r"\| `([^`]+)` \| ([^|]+) \| `([^`]+)` \| ([^|]+) \| `([^`]+)` \| ([^|]+) \|"
        matches = re.finditer(pattern, table_section)

        for match in matches:
            components.append(ParsedComponent(
                name=match.group(1),
                version=match.group(2).strip(),
                purl=match.group(3),
                type=match.group(4).strip(),
                source=match.group(5),
                license=match.group(6).strip(),
            ))

        return components

    def _extract_dependencies(self, content: str) -> List[str]:
        """Extract dependencies from Dependency Inventory."""
        dependencies = []
        
        # Find the Dependency Inventory section
        section_start = content.find("### Dependency Inventory (Raw)")
        if section_start == -1:
            return dependencies

        section = content[section_start:]
        section_end = section.find("\n##", 1)
        if section_end != -1:
            section = section[:section_end]

        # Extract bullet points
        pattern = r"- `?([^`\n]+)`?\n"
        matches = re.finditer(pattern, section)
        
        for match in matches:
            dep = match.group(1).strip()
            if dep and not dep.startswith("_") and dep != "No dependencies detected":
                dependencies.append(dep)

        return dependencies

    def _extract_dependency_sources(self, content: str) -> List[str]:
        """Extract dependency source files."""
        sources = []
        
        section_start = content.find("_Sources:_")
        if section_start == -1:
            return sources

        section = content[section_start:]
        section_end = section.find("\n##", 1)
        if section_end != -1:
            section = section[:section_end]

        pattern = r"- `([^`]+)`"
        matches = re.finditer(pattern, section)
        
        for match in matches:
            sources.append(match.group(1))

        return sources

    def _extract_files(self, content: str) -> List[ParsedFileInfo]:
        """Extract file information from Integrity Manifest."""
        files = []
        
        # Find the manifest table
        table_start = content.find("| Path | Size (bytes) | SHA256 | Chunks |")
        if table_start == -1:
            return files

        table_section = content[table_start:]
        table_end = table_section.find("\n##", 1)
        if table_end != -1:
            table_section = table_section[:table_end]

        # Parse table rows
        # Format: | `path` | size | `sha256` | chunks |
        pattern = r"\| `([^`]+)` \| (\d+) \| `([^`]+)` \| (\d+) \|"
        matches = re.finditer(pattern, table_section)

        for match in matches:
            files.append(ParsedFileInfo(
                path=match.group(1),
                size=int(match.group(2)),
                sha256=match.group(3),
                chunks=int(match.group(4)),
            ))

        return files

    def _extract_project_metadata(self, content: str) -> Dict[str, str]:
        """Extract project metadata."""
        metadata = {}
        
        section_start = content.find("## Project Metadata")
        if section_start == -1:
            return metadata

        section = content[section_start:]
        section_end = section.find("\n##", 1)
        if section_end != -1:
            section = section[:section_end]

        # Extract key-value pairs
        patterns = {
            "name": r"\*\*Name:\*\* `([^`]+)`",
            "version": r"\*\*Version:\*\* `([^`]+)`",
            "description": r"\*\*Description:\*\* (.+?)\n",
            "license": r"\*\*License:\*\* (.+?)\n",
            "homepage": r"\*\*Homepage:\*\* (.+?)\n",
            "repository": r"\*\*Repository:\*\* (.+?)\n",
            "requires_python": r"\*\*Requires Python:\*\* `([^`]+)`",
        }

        for key, pattern in patterns.items():
            match = re.search(pattern, section)
            if match:
                metadata[key] = match.group(1).strip()

        return metadata

