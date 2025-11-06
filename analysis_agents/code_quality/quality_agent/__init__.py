"""Code quality analysis agent for Python repositories."""

from .analyzer import QualityAnalyzer
from .cli import main
from .version import __version__

__all__ = ["__version__", "QualityAnalyzer", "main"]

