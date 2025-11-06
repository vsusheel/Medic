"""Documentation analysis agent for Python repositories."""

from .analyzer import DocumentationAnalyzer
from .cli import main
from .version import __version__

__all__ = ["__version__", "DocumentationAnalyzer", "main"]

