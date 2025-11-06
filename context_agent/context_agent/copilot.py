"""Integration helpers for GitHub Copilot via the GitHub CLI."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from textwrap import dedent
from typing import Optional

from .context_builder import FileContext, RepositoryContext


class CopilotInvocationError(RuntimeError):
    """Raised when the Copilot invocation fails."""


@dataclass
class CopilotResult:
    """Result payload for a Copilot summary invocation."""

    prompt: str
    output: str
    model: str


def run_copilot_summary(
    context: RepositoryContext,
    *,
    model: str = "gpt-4o-mini",
    extra_instructions: Optional[str] = None,
    top_files: int = 6,
) -> CopilotResult:
    """Use `gh copilot chat` to request a high-level project summary."""

    if shutil.which("gh") is None:
        raise CopilotInvocationError(
            "GitHub CLI ('gh') is not installed or not on PATH; install it and authenticate with `gh auth login`."
        )

    prompt = build_summary_prompt(context, extra_instructions=extra_instructions, top_files=top_files)

    command = [
        "gh",
        "copilot",
        "chat",
        "--model",
        model,
        "--prompt",
        prompt,
        "--no-cache",
    ]

    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:  # pragma: no cover - depends on external tool
        stderr = exc.stderr.strip() if exc.stderr else "Copilot invocation failed."
        raise CopilotInvocationError(stderr) from exc

    output = result.stdout.strip()
    if not output:
        raise CopilotInvocationError("Copilot did not return any output.")

    return CopilotResult(prompt=prompt, output=output, model=model)


def build_summary_prompt(
    context: RepositoryContext,
    *,
    extra_instructions: Optional[str] = None,
    top_files: int = 6,
) -> str:
    """Create a focused prompt for Copilot based on repository metadata."""

    top_file_summaries = _format_top_files(context.files, top_files)

    dependencies = "\n".join(f"- {dep}" for dep in context.dependencies) or "- <none detected>"

    prompt = dedent(
        f"""
        You are assisting with a high-level understanding of the repository '{context.repo_name}'.
        Provide a concise architectural overview touching on purpose, major components, and likely extension points.

        Repository metadata:
        - Root path: {context.root}
        - Generated at: {context.generated_at}
        - Python version: {context.python_version}
        - Files scanned: {context.stats.get('file_count')}
        - Total bytes: {context.stats.get('total_bytes')}
        - Dependencies:\n{dependencies}

        Key modules:
        {top_file_summaries}

        Guidelines:
        - Focus on overarching responsibilities, interactions, and patterns.
        - Highlight noteworthy dependencies or entry points.
        - Suggest potential areas for exploration or caution.
        - Keep it under 250 words.
        """
    ).strip()

    if extra_instructions:
        prompt += "\n\nAdditional instructions:\n" + extra_instructions.strip()

    return prompt


def _format_top_files(files: list[FileContext], top_files: int) -> str:
    selected = sorted(files, key=lambda item: item.size, reverse=True)[:top_files]
    if not selected:
        return "- <no Python modules found>"

    lines = []
    for file_context in selected:
        summary = file_context.summary
        module_doc = summary.module_docstring if summary else None
        classes = ", ".join(cls.name for cls in summary.classes) if summary and summary.classes else ""
        functions = ", ".join(func.name for func in summary.functions) if summary and summary.functions else ""
        components = ", ".join(filter(None, [classes, functions]))
        descriptor_parts = [f"`{file_context.path}` ({file_context.size} bytes)"]
        if module_doc:
            descriptor_parts.append(f"doc: {module_doc[:160]}" + ("..." if len(module_doc) > 160 else ""))
        if components:
            descriptor_parts.append(f"defines: {components}")
        lines.append("- " + "; ".join(descriptor_parts))
    return "\n".join(lines)
