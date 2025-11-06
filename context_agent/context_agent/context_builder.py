"""Tools for constructing context snapshots of Python repositories."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import ast
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Iterable, Iterator, List, Optional

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python <3.11 fallback
    import tomli as tomllib  # type: ignore


DEFAULT_EXCLUDE_DIRS = {".git", "__pycache__", ".mypy_cache", ".pytest_cache"}
DEFAULT_INCLUDE_EXTS = {".py", ".pyi"}


@dataclass
class FunctionSummary:
    """Lightweight description of a function or method."""

    name: str
    signature: str
    docstring: Optional[str]


@dataclass
class ClassSummary:
    """Structured view of a class."""

    name: str
    bases: List[str]
    docstring: Optional[str]
    methods: List[FunctionSummary]


@dataclass
class ModuleSummary:
    """Summary of a Python module."""

    module_docstring: Optional[str]
    imports: List[str]
    classes: List[ClassSummary]
    functions: List[FunctionSummary]


@dataclass
class FileChunk:
    """A slice of file contents that can be fed to an LLM."""

    index: int
    start_line: int
    end_line: int
    sha256: str
    text: str


@dataclass
class FileContext:
    """Full context for an individual repository file."""

    path: str
    language: str
    size: int
    sha256: str
    summary: Optional[ModuleSummary]
    chunks: List[FileChunk]


@dataclass
class Component:
    """SBOM-like component information for a dependency."""

    name: str
    version: Optional[str]
    purl: Optional[str]  # Package URL (pkg:pypi/name@version)
    license: Optional[str]
    source: str  # Where this dependency was found
    type: str = "pypi"  # Package type


@dataclass
class ProjectMetadata:
    """Project metadata extracted from pyproject.toml or similar."""

    name: Optional[str]
    version: Optional[str]
    description: Optional[str]
    authors: List[str]
    license: Optional[str]
    license_text: Optional[str]
    homepage: Optional[str]
    repository: Optional[str]
    requires_python: Optional[str]


@dataclass
class RepositoryContext:
    """Top-level repository snapshot payload."""

    repo_name: str
    root: str
    generated_at: str
    python_version: str
    dependency_sources: List[str]
    dependencies: List[str]
    components: List[Component]  # SBOM-like components
    project_metadata: Optional[ProjectMetadata]
    files: List[FileContext]
    stats: dict
    manifest: dict

    def to_dict(self) -> dict:
        """Convert to a JSON-ready dict, expanding dataclasses recursively."""

        def convert(value):  # type: ignore[no-untyped-def]
            if isinstance(value, (FileContext, ModuleSummary, ClassSummary, FunctionSummary, FileChunk, Component, ProjectMetadata)):
                return convert(asdict(value))
            if isinstance(value, list):
                return [convert(item) for item in value]
            if isinstance(value, dict):
                return {key: convert(val) for key, val in value.items()}
            return value

        return convert(asdict(self))


class ContextBuilder:
    """Construct context snapshots for a repository."""

    def __init__(
        self,
        repo_path: Path | str,
        *,
        include_extensions: Iterable[str] = DEFAULT_INCLUDE_EXTS,
        exclude_dirs: Iterable[str] = DEFAULT_EXCLUDE_DIRS,
        chunk_char_limit: int = 2000,
        max_file_size: int = 200_000,
        include_code: bool = True,
    ) -> None:
        self.repo_path = Path(repo_path).expanduser().resolve()
        self.include_extensions = {ext if ext.startswith(".") else f".{ext}" for ext in include_extensions}
        self.exclude_dirs = set(exclude_dirs)
        self.chunk_char_limit = max(256, chunk_char_limit)
        self.max_file_size = max_file_size
        self.include_code = include_code
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def build(self) -> RepositoryContext:
        """Build the repository context."""

        files = list(self._iter_files())
        file_contexts: List[FileContext] = []
        manifest_entries: List[dict] = []
        total_size = 0
        total_chunks = 0

        for file_path in files:
            context = self._build_file_context(file_path)
            file_contexts.append(context)
            total_size += context.size
            total_chunks += len(context.chunks)
            manifest_entries.append(
                {
                    "path": context.path,
                    "sha256": context.sha256,
                    "size": context.size,
                    "chunk_sha256": [chunk.sha256 for chunk in context.chunks],
                    "chunk_count": len(context.chunks),
                }
            )

        manifest_hash = self._manifest_digest(manifest_entries)

        dependency_sources: List[str] = []
        dependencies = sorted(self._collect_dependencies(dependency_sources))
        components = self._collect_components(dependency_sources)
        project_metadata = self._extract_project_metadata()

        metadata_stats = {
            "file_count": len(file_contexts),
            "total_bytes": total_size,
            "chunk_count": total_chunks,
            "chunk_char_limit": self.chunk_char_limit,
            "max_file_size": self.max_file_size,
        }

        manifest = {
            "hash_algorithm": "sha256",
            "hash": manifest_hash,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "files": manifest_entries,
        }

        repo_name = self.repo_path.name
        repo_context = RepositoryContext(
            repo_name=repo_name,
            root=str(self.repo_path),
            generated_at=datetime.now(timezone.utc).isoformat(),
            python_version=self._python_version_string(),
            dependency_sources=dependency_sources,
            dependencies=dependencies,
            components=components,
            project_metadata=project_metadata,
            files=file_contexts,
            stats=metadata_stats,
            manifest=manifest,
        )
        return repo_context

    # ------------------------------------------------------------------
    # File iteration
    # ------------------------------------------------------------------
    def _iter_files(self) -> Iterator[Path]:
        """Yield repository files that should be considered for context."""

        for root, dirs, files in os.walk(self.repo_path):
            root_path = Path(root)
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            for filename in files:
                file_path = root_path / filename
                if not self._should_include(file_path):
                    continue
                yield file_path

    def _should_include(self, file_path: Path) -> bool:
        return file_path.suffix in self.include_extensions

    # ------------------------------------------------------------------
    # File processing
    # ------------------------------------------------------------------
    def _build_file_context(self, file_path: Path) -> FileContext:
        """Build context for a single file."""

        relative_path = str(file_path.relative_to(self.repo_path))
        text = file_path.read_text(encoding="utf-8")
        file_size = len(text.encode("utf-8"))
        if file_size > self.max_file_size:
            raise ValueError(
                f"File '{relative_path}' exceeds max size ({file_size} bytes > {self.max_file_size} bytes)."
            )

        file_hash = sha256_digest(text)

        summary = self._summarize_python_module(text, file_path)

        chunks: List[FileChunk] = []
        if self.include_code:
            chunks = list(self._chunk_text(text))

        return FileContext(
            path=relative_path,
            language="python",
            size=file_size,
            sha256=file_hash,
            summary=summary,
            chunks=chunks,
        )

    def _chunk_text(self, text: str) -> Iterator[FileChunk]:
        lines = text.splitlines()
        # Preserve trailing newline information by checking original string
        if text.endswith("\n"):
            lines.append("")

        chunk_lines: List[str] = []
        char_count = 0
        chunk_index = 0
        chunk_start_line = 1

        for line_index, line in enumerate(lines, start=1):
            segment = line if line_index == len(lines) and not text.endswith("\n") else f"{line}\n"
            prospective = char_count + len(segment)
            if chunk_lines and prospective > self.chunk_char_limit:
                chunk_text = "".join(chunk_lines)
                chunk_sha = sha256_digest(chunk_text)
                chunk_end_line = line_index - 1
                yield FileChunk(
                    index=chunk_index,
                    start_line=chunk_start_line,
                    end_line=chunk_end_line,
                    sha256=chunk_sha,
                    text=chunk_text,
                )
                chunk_index += 1
                chunk_lines = []
                char_count = 0
                chunk_start_line = line_index

            chunk_lines.append(segment)
            char_count += len(segment)

        if chunk_lines:
            chunk_text = "".join(chunk_lines)
            chunk_sha = sha256_digest(chunk_text)
            chunk_end_line = chunk_start_line + len(chunk_lines) - 1
            yield FileChunk(
                index=chunk_index,
                start_line=chunk_start_line,
                end_line=chunk_end_line,
                sha256=chunk_sha,
                text=chunk_text,
            )

    # ------------------------------------------------------------------
    # Summaries & metadata
    # ------------------------------------------------------------------
    def _summarize_python_module(self, text: str, file_path: Path) -> Optional[ModuleSummary]:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return None

        module_doc = ast.get_docstring(tree, clean=True)
        imports: List[str] = []
        classes: List[ClassSummary] = []
        functions: List[FunctionSummary] = []

        for node in tree.body:
            if isinstance(node, ast.Import):
                imports.extend(self._format_import(alias.name, alias.asname) for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append(self._format_import(f"{module}.{alias.name}" if module else alias.name, alias.asname))
            elif isinstance(node, ast.FunctionDef):
                functions.append(self._summarize_function(node))
            elif isinstance(node, ast.AsyncFunctionDef):
                functions.append(self._summarize_function(node, is_async=True))
            elif isinstance(node, ast.ClassDef):
                classes.append(self._summarize_class(node))

        return ModuleSummary(
            module_docstring=module_doc,
            imports=sorted(set(imports)),
            classes=classes,
            functions=functions,
        )

    def _summarize_function(self, node: ast.AST, is_async: bool = False) -> FunctionSummary:
        assert isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        name = node.name
        signature = self._signature_from_args(node.args)
        prefix = "async " if is_async else ""
        docstring = ast.get_docstring(node, clean=True)
        return FunctionSummary(name=f"{prefix}{name}", signature=f"def {name}{signature}", docstring=docstring)

    def _summarize_class(self, node: ast.ClassDef) -> ClassSummary:
        name = node.name
        bases = [ast.unparse(base) for base in node.bases] if node.bases else []
        docstring = ast.get_docstring(node, clean=True)
        methods: List[FunctionSummary] = []

        for child in node.body:
            if isinstance(child, ast.FunctionDef):
                methods.append(self._summarize_function(child))
            elif isinstance(child, ast.AsyncFunctionDef):
                methods.append(self._summarize_function(child, is_async=True))

        return ClassSummary(name=name, bases=bases, docstring=docstring, methods=methods)

    def _signature_from_args(self, args: ast.arguments) -> str:
        def render_arg(arg: ast.arg, default: Optional[ast.AST] = None, annotation: Optional[ast.AST] = None) -> str:
            text = arg.arg
            if annotation is not None:
                text += f": {ast.unparse(annotation)}"
            if default is not None:
                text += f" = {ast.unparse(default)}"
            return text

        parts: List[str] = []

        defaults = list(args.defaults)
        positional = list(args.posonlyargs) + list(args.args)
        posonly_count = len(args.posonlyargs)
        default_offset = len(positional) - len(defaults)

        for idx, arg in enumerate(positional):
            default = None
            if idx >= default_offset:
                default = defaults[idx - default_offset]
            parts.append(render_arg(arg, default=default, annotation=arg.annotation))
            if posonly_count and idx + 1 == posonly_count:
                parts.append("/")

        if args.vararg is not None:
            vararg = f"*{args.vararg.arg}"
            if args.vararg.annotation is not None:
                vararg += f": {ast.unparse(args.vararg.annotation)}"
            parts.append(vararg)
        elif args.kwonlyargs:
            parts.append("*")

        for kwarg, default in zip(args.kwonlyargs, args.kw_defaults):
            parts.append(render_arg(kwarg, default=default, annotation=kwarg.annotation))

        if args.kwarg is not None:
            kwarg = f"**{args.kwarg.arg}"
            if args.kwarg.annotation is not None:
                kwarg += f": {ast.unparse(args.kwarg.annotation)}"
            parts.append(kwarg)

        return f"({', '.join(parts)})"

    def _format_import(self, name: str, alias: Optional[str]) -> str:
        return f"{name} as {alias}" if alias else name

    def _collect_dependencies(self, sources: List[str]) -> set[str]:
        dependencies: set[str] = set()
        pyproject = self.repo_path / "pyproject.toml"
        if pyproject.exists():
            sources.append(str(pyproject.relative_to(self.repo_path)))
            with pyproject.open("rb") as handle:
                data = tomllib.load(handle)
            project = data.get("project")
            if project:
                deps = project.get("dependencies") or []
                dependencies.update(dep.strip() for dep in deps)
                if (opt_deps := project.get("optional-dependencies")):
                    for group in opt_deps.values():
                        dependencies.update(dep.strip() for dep in group)

        requirements = self.repo_path / "requirements.txt"
        if requirements.exists():
            sources.append(str(requirements.relative_to(self.repo_path)))
            for line in requirements.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if stripped and not stripped.startswith("#"):
                    dependencies.add(stripped)

        return dependencies

    def _parse_dependency_spec(self, spec: str) -> tuple[str, Optional[str]]:
        """Parse a dependency specification string into name and version.
        
        Returns (name, version) where version may be None if not specified.
        Handles formats like: package>=1.0.0, package==1.0.0, package, etc.
        """
        # Remove markers (e.g., "; python_version < '3.11'")
        spec = spec.split(";")[0].strip()
        
        # Match package name and version constraints
        # Pattern: package_name[extra]>=version or package_name==version, etc.
        match = re.match(r"^([a-zA-Z0-9_-]+(?:\[[^\]]+\])?)(.*)$", spec)
        if not match:
            return (spec, None)
        
        name = match.group(1).split("[")[0]  # Remove extras
        version_constraint = match.group(2).strip()
        
        if not version_constraint:
            return (name, None)
        
        # Extract version from constraints like >=1.0.0, ==1.0.0, ~=1.0.0
        version_match = re.search(r"([=~<>!]+)\s*([0-9.]+[a-zA-Z0-9.]*)", version_constraint)
        if version_match:
            return (name, version_match.group(2))
        
        return (name, None)

    def _generate_purl(self, name: str, version: Optional[str]) -> str:
        """Generate a Package URL (purl) for a Python package."""
        if version:
            return f"pkg:pypi/{name}@{version}"
        return f"pkg:pypi/{name}"

    def _collect_components(self, sources: List[str]) -> List[Component]:
        """Collect SBOM-like component information from dependency sources."""
        components: List[Component] = []
        seen_names = set()
        
        # Parse pyproject.toml
        pyproject = self.repo_path / "pyproject.toml"
        if pyproject.exists():
            try:
                with pyproject.open("rb") as handle:
                    data = tomllib.load(handle)
                project = data.get("project", {})
                
                deps = project.get("dependencies", [])
                for dep_spec in deps:
                    name, version = self._parse_dependency_spec(dep_spec.strip())
                    if name not in seen_names:
                        components.append(Component(
                            name=name,
                            version=version,
                            purl=self._generate_purl(name, version),
                            license=None,  # Would need to fetch from PyPI
                            source=str(pyproject.relative_to(self.repo_path)),
                            type="pypi"
                        ))
                        seen_names.add(name)
                
                # Optional dependencies
                if opt_deps := project.get("optional-dependencies"):
                    for group in opt_deps.values():
                        for dep_spec in group:
                            name, version = self._parse_dependency_spec(dep_spec.strip())
                            if name not in seen_names:
                                components.append(Component(
                                    name=name,
                                    version=version,
                                    purl=self._generate_purl(name, version),
                                    license=None,
                                    source=str(pyproject.relative_to(self.repo_path)),
                                    type="pypi"
                                ))
                                seen_names.add(name)
            except Exception:
                pass  # Skip if parsing fails
        
        # Parse requirements.txt
        requirements = self.repo_path / "requirements.txt"
        if requirements.exists():
            try:
                for line in requirements.read_text(encoding="utf-8").splitlines():
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#"):
                        name, version = self._parse_dependency_spec(stripped)
                        if name not in seen_names:
                            components.append(Component(
                                name=name,
                                version=version,
                                purl=self._generate_purl(name, version),
                                license=None,
                                source=str(requirements.relative_to(self.repo_path)),
                                type="pypi"
                            ))
                            seen_names.add(name)
            except Exception:
                pass  # Skip if parsing fails
        
        return sorted(components, key=lambda c: c.name.lower())

    def _extract_project_metadata(self) -> Optional[ProjectMetadata]:
        """Extract project metadata from pyproject.toml."""
        pyproject = self.repo_path / "pyproject.toml"
        if not pyproject.exists():
            return None
        
        try:
            with pyproject.open("rb") as handle:
                data = tomllib.load(handle)
            
            project = data.get("project", {})
            
            # Extract authors
            authors: List[str] = []
            if "authors" in project:
                for author in project["authors"]:
                    if isinstance(author, dict):
                        name = author.get("name", "")
                        email = author.get("email", "")
                        if email:
                            authors.append(f"{name} <{email}>")
                        else:
                            authors.append(name)
                    elif isinstance(author, str):
                        authors.append(author)
            
            # Extract license
            license_info = project.get("license")
            license_text = None
            license_name = None
            if isinstance(license_info, dict):
                license_text = license_info.get("text")
                license_name = license_info.get("text") or license_info.get("file")
            elif isinstance(license_info, str):
                license_name = license_info
            
            # Extract URLs
            urls = project.get("urls", {})
            homepage = urls.get("Homepage") or urls.get("homepage")
            repository = urls.get("Repository") or urls.get("repository") or urls.get("Source")
            
            return ProjectMetadata(
                name=project.get("name"),
                version=project.get("version"),
                description=project.get("description"),
                authors=authors,
                license=license_name,
                license_text=license_text,
                homepage=homepage,
                repository=repository,
                requires_python=project.get("requires-python")
            )
        except Exception:
            return None

    def _manifest_digest(self, manifest_entries: List[dict]) -> str:
        parts = [f"{entry['path']}:{entry['sha256']}" for entry in sorted(manifest_entries, key=lambda item: item["path"])]
        payload = "|".join(parts)
        return sha256_digest(payload)

    def _python_version_string(self) -> str:
        from platform import python_version

        return python_version()


def sha256_digest(text: str) -> str:
    """Return the SHA256 hexdigest of text."""

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dump_json(payload: RepositoryContext, output_path: Path) -> None:
    """Serialize repository context to JSON."""

    json_text = json.dumps(payload.to_dict(), indent=2, ensure_ascii=False)
    output_path.write_text(json_text, encoding="utf-8")
