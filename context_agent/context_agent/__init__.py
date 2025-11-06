"""Context agent package for building Copilot-friendly repository snapshots."""

from .context_builder import ContextBuilder, RepositoryContext
from .copilot import CopilotResult, CopilotInvocationError, build_summary_prompt, run_copilot_summary
from .markdown import context_to_markdown
from .version import __version__

__all__ = [
    "__version__",
    "ContextBuilder",
    "RepositoryContext",
    "context_to_markdown",
    "run_copilot_summary",
    "build_summary_prompt",
    "CopilotResult",
    "CopilotInvocationError",
]
