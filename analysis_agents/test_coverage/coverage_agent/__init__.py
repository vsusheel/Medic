"""Test coverage analysis agent for Python repositories."""

from .analyzer import CoverageAnalyzer
from .cli import main
from .version import __version__

__all__ = ["__version__", "CoverageAnalyzer", "main"]

