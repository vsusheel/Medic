"""Markdown serialization for repository context payloads."""

from __future__ import annotations

from io import StringIO
from textwrap import indent
from typing import Optional

from .context_builder import (
    ClassSummary,
    Component,
    FileChunk,
    FileContext,
    FunctionSummary,
    ModuleSummary,
    ProjectMetadata,
    RepositoryContext,
)


def context_to_markdown(
    context: RepositoryContext,
    *,
    include_code: bool = True,
    copilot_summary: Optional[str] = None,
) -> str:
    """Render repository context as a Markdown document."""

    buffer = StringIO()
    write = buffer.write

    write(f"# Software Bill of Materials · {context.repo_name}\n\n")

    if copilot_summary:
        write("## Copilot Summary\n")
        write(copilot_summary.strip() + "\n\n")

    # Project Metadata Section
    if context.project_metadata:
        write("## Project Metadata\n")
        _write_project_metadata(write, context.project_metadata)
        write("\n")

    write("## Overview\n")
    write(f"- Generated at: {context.generated_at}\n")
    write(f"- Root: `{context.root}`\n")
    write(f"- Python version: {context.python_version}\n")
    write(f"- Files scanned: {context.stats.get('file_count', 0)}\n")
    write(f"- Total bytes: {context.stats.get('total_bytes', 0)}\n")
    write(f"- Chunk count: {context.stats.get('chunk_count', 0)} (limit {context.stats.get('chunk_char_limit')})\n\n")

    # SBOM Components Section
    write("## Software Bill of Materials (SBOM)\n\n")
    write("### Components\n\n")
    if context.components:
        write("| Component | Version | PURL | Type | Source | License |\n")
        write("| --- | --- | --- | --- | --- | --- |\n")
        for component in context.components:
            version = component.version or "_unspecified_"
            purl = component.purl or "_N/A_"
            license_info = component.license or "_unknown_"
            write(
                f"| `{component.name}` | {version} | `{purl}` | {component.type} | `{component.source}` | {license_info} |\n"
            )
        write("\n")
    else:
        write("- _No components detected._\n\n")

    # Dependency Inventory (legacy format for backward compatibility)
    write("### Dependency Inventory (Raw)\n")
    if context.dependencies:
        for dep in context.dependencies:
            write(f"- {dep}\n")
    else:
        write("- _No dependencies detected._\n")
    if context.dependency_sources:
        write("\n_Sources:_\n")
        for source in context.dependency_sources:
            write(f"- `{source}`\n")
    write("\n")

    write("## Integrity Manifest\n")
    manifest = context.manifest
    write(f"- Hash algorithm: {manifest.get('hash_algorithm', 'sha256')}\n")
    write(f"- Manifest hash: `{manifest.get('hash')}`\n")
    write(f"- Generated at: {manifest.get('generated_at')}\n")
    write("\n| Path | Size (bytes) | SHA256 | Chunks |\n")
    write("| --- | ---: | --- | ---: |\n")
    for entry in manifest.get("files", []):
        write(
            f"| `{entry['path']}` | {entry['size']} | `{entry['sha256']}` | {entry['chunk_count']} |\n"
        )
    write("\n")

    write("## File Details\n")
    for file_context in context.files:
        _write_file_section(write, file_context, include_code=include_code)

    return buffer.getvalue()


def _write_file_section(write, file_context: FileContext, *, include_code: bool) -> None:
    write(f"\n### File · `{file_context.path}`\n")
    write(f"- Language: {file_context.language}\n")
    write(f"- Size: {file_context.size} bytes\n")
    write(f"- SHA256: `{file_context.sha256}`\n")
    write(f"- Chunk count: {len(file_context.chunks)}\n")

    if file_context.summary:
        write("\n#### Module Summary\n")
        _write_module_summary(write, file_context.summary)

    if include_code and file_context.chunks:
        write("\n#### Chunks\n")
        for chunk in file_context.chunks:
            _write_chunk_section(write, chunk, file_context.language)


def _write_module_summary(write, summary: ModuleSummary) -> None:
    if summary.module_docstring:
        write("\n> " + summary.module_docstring.replace("\n", "\n> ") + "\n")

    if summary.imports:
        write("\n**Imports**\n")
        for item in summary.imports:
            write(f"- `{item}`\n")

    if summary.functions:
        write("\n**Module Functions**\n")
        for func in summary.functions:
            _write_function_summary(write, func)

    if summary.classes:
        write("\n**Classes**\n")
        for cls in summary.classes:
            _write_class_summary(write, cls)


def _write_function_summary(write, func: FunctionSummary) -> None:
    write(f"- `{func.signature}`\n")
    if func.docstring:
        write(indent(func.docstring, "  > ") + "\n")


def _write_class_summary(write, cls: ClassSummary) -> None:
    base_list = f"({', '.join(cls.bases)})" if cls.bases else ""
    write(f"- `class {cls.name}{base_list}`\n")
    if cls.docstring:
        write(indent(cls.docstring, "  > ") + "\n")
    if cls.methods:
        write("  - **Methods**\n")
        for method in cls.methods:
            signature = method.signature.replace("def ", "")
            write(f"    - `{signature}`\n")
            if method.docstring:
                write(indent(method.docstring, "      > ") + "\n")


def _write_chunk_section(write, chunk: FileChunk, language_hint: str) -> None:
    write(f"\n##### Chunk {chunk.index} · lines {chunk.start_line}-{chunk.end_line}\n")
    write(f"- SHA256: `{chunk.sha256}`\n")
    open_fence = _open_fence(language_hint)
    write(f"\n{open_fence}\n")
    write(chunk.text.rstrip("\n") + "\n")
    write("```\n")


def _open_fence(language_hint: str) -> str:
    language_map = {
        "python": "```python",
        "py": "```python",
        "text": "```",
    }
    return language_map.get(language_hint.lower(), "```python")


def _write_project_metadata(write, metadata: ProjectMetadata) -> None:
    """Write project metadata section in SBOM format."""
    if metadata.name:
        write(f"- **Name:** `{metadata.name}`\n")
    if metadata.version:
        write(f"- **Version:** `{metadata.version}`\n")
    if metadata.description:
        write(f"- **Description:** {metadata.description}\n")
    if metadata.authors:
        write(f"- **Authors:**\n")
        for author in metadata.authors:
            write(f"  - {author}\n")
    if metadata.license:
        write(f"- **License:** {metadata.license}\n")
    if metadata.license_text:
        write(f"- **License Text:**\n")
        write(f"  ```\n")
        write(indent(metadata.license_text, "  "))
        write(f"\n  ```\n")
    if metadata.homepage:
        write(f"- **Homepage:** {metadata.homepage}\n")
    if metadata.repository:
        write(f"- **Repository:** {metadata.repository}\n")
    if metadata.requires_python:
        write(f"- **Requires Python:** `{metadata.requires_python}`\n")
