"""Custom exceptions for the company-analyzer library."""


class CompanyAnalyzerError(Exception):
    """Base exception for company-analyzer library."""
    pass


class CompanyNotFoundError(CompanyAnalyzerError):
    """Raised when ticker symbol not found."""
    pass


class DataProviderError(CompanyAnalyzerError):
    """Raised when external data provider fails."""
    pass


class InvalidTickerError(CompanyAnalyzerError):
    """Raised when ticker format is invalid."""
    pass


class InsufficientDataError(CompanyAnalyzerError):
    """Raised when insufficient data for requested analysis."""
    pass
