"""Summary agent for aggregating analysis results."""

from .aggregator import SummaryAggregator
from .cli import main
from .version import __version__

__all__ = ["__version__", "SummaryAggregator", "main"]

