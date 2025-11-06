"""Command-line interface for the context agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .context_builder import ContextBuilder
from .copilot import CopilotInvocationError, run_copilot_summary
from .markdown import context_to_markdown


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a Markdown context snapshot for a Python repository.",
    )
    parser.add_argument(
        "repo",
        nargs="?",
        default=".",
        help="Path to the repository root (default: current directory).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="context_snapshot.md",
        help="Markdown output file path (default: context_snapshot.md).",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=2000,
        dest="chunk_size",
        help="Approximate maximum characters per chunk (default: 2000).",
    )
    parser.add_argument(
        "--max-file-size",
        type=int,
        default=200_000,
        dest="max_file_size",
        help="Maximum file size in bytes to include (default: 200000).",
    )
    parser.add_argument(
        "--no-code",
        action="store_true",
        help="Skip embedding code chunks; only include metadata and summaries.",
    )
    parser.add_argument(
        "--copilot-summary",
        action="store_true",
        help="Request a high-level summary from GitHub Copilot and embed it in the Markdown output.",
    )
    parser.add_argument(
        "--copilot-model",
        default="gpt-4o-mini",
        help="Model identifier to pass to `gh copilot chat` (default: gpt-4o-mini).",
    )
    parser.add_argument(
        "--copilot-extra",
        default=None,
        help="Additional instructions to append to the Copilot prompt.",
    )
    parser.add_argument(
        "--copilot-top-files",
        type=int,
        default=6,
        help="Number of largest files to highlight in the Copilot prompt (default: 6).",
    )

    args = parser.parse_args(argv)

    repo_path = Path(args.repo).expanduser().resolve()
    builder = ContextBuilder(
        repo_path,
        chunk_char_limit=args.chunk_size,
        max_file_size=args.max_file_size,
        include_code=not args.no_code,
    )
    context = builder.build()
    copilot_summary = None
    if args.copilot_summary:
        try:
            copilot_result = run_copilot_summary(
                context,
                model=args.copilot_model,
                extra_instructions=args.copilot_extra,
                top_files=max(1, args.copilot_top_files),
            )
        except CopilotInvocationError as exc:
            raise SystemExit(f"Copilot summary failed: {exc}") from exc

        copilot_summary = _format_copilot_section(copilot_result.output, copilot_result.model, copilot_result.prompt)

    markdown = context_to_markdown(
        context,
        include_code=not args.no_code,
        copilot_summary=copilot_summary,
    )

    output_path = Path(args.output).expanduser().resolve()
    output_path.write_text(markdown, encoding="utf-8")

    return 0


def _format_copilot_section(output: str, model: str, prompt: str) -> str:
    section = f"**Model:** `{model}`\n\n{output.strip()}"
    if prompt.strip():
        section += (
            "\n\n<details><summary>Prompt sent to Copilot</summary>\n\n````\n"
            + prompt.strip()
            + "\n````\n\n</details>"
        )
    return section


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
