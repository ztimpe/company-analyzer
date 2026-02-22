# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-XX

### Added
- Initial release of Company Analyzer
- Financial statement retrieval (income statement, balance sheet, cash flow)
- Key metrics calculation (ROE, ROA, profit margins, debt ratios)
- Free cash flow calculation
- Multi-year historical data support (up to 20+ years)
- IPO year extraction from SEC filings
- Stock performance metrics with S&P 500 comparison
- Technical momentum indicators (MA50, MA200, RSI, trend analysis)
- Shareholder metrics (dividends, buybacks, share issuance)
- Competitor comparison functionality
- DuckDB-based caching for fast repeated access
- Comprehensive docstrings with beginner-friendly explanations
- Example scripts and Jupyter notebooks
- Pretty print formatting helpers

### Features
- Support for annual and quarterly data
- Automatic data caching with DuckDB
- Integration with yfinance for stock prices and market data
- Extensive error handling with helpful messages
- Database lock detection with clear resolution steps

### Documentation
- Comprehensive README with examples
- LEARNING_JOURNAL with financial concepts explained
- Setup guide for new users
- Contributing guidelines
- MIT License

### Dependencies
- edgartools >= 2.0.0
- polars >= 0.20.0
- duckdb >= 0.10.0
- python-dateutil >= 2.8.0
- yfinance >= 0.2.0

## [Unreleased]

### Planned Features
- Stock split data extraction
- More competitor identification methods
- Additional financial ratios
- Export to Excel/CSV functionality
- Web dashboard (optional)
- PyPI package distribution

---

[0.1.0]: https://github.com/ztimpe/company-analyzer/releases/tag/v0.1.0
