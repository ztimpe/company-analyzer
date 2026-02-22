"""
Company Analyzer - A Python library for analyzing publicly traded companies.

This library provides programmatic access to financial data and stock performance
metrics for publicly traded companies, with built-in S&P 500 comparison capabilities.
"""

__version__ = "0.1.0"

from company_analyzer.analyzer import CompanyAnalyzer
from company_analyzer.market_index import MarketIndexProvider
from company_analyzer.exceptions import (
    CompanyAnalyzerError,
    CompanyNotFoundError,
    DataProviderError,
    InvalidTickerError,
    InsufficientDataError,
)

__all__ = [
    "CompanyAnalyzer",
    "MarketIndexProvider",
    "CompanyAnalyzerError",
    "CompanyNotFoundError",
    "DataProviderError",
    "InvalidTickerError",
    "InsufficientDataError",
]
