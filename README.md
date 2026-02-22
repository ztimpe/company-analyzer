# Company Analyzer

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A Python library for analyzing publicly traded companies using SEC EDGAR data. Get financial statements, calculate key metrics, analyze shareholder returns, and compare companies - all with automatic caching for fast repeated access.

## Features

- **Financial Statements**: Income statement, balance sheet, cash flow (annual & quarterly)
- **Key Metrics**: Net profit margin, ROE, ROA, free cash flow, debt ratios
- **Shareholder Analysis**: Dividends, buybacks, share issuance, payout ratios
- **Stock Data**: Historical shares outstanding
- **Stock Performance**: Returns analysis with S&P 500 comparison (via yfinance)
- **Technical Indicators**: Moving averages, RSI, trend analysis (via yfinance)
- **Market Comparison**: Compare stock performance against S&P 500
- **Competitor Comparison**: Compare metrics across multiple companies
- **Smart Caching**: DuckDB-based local cache for fast repeated access
- **Historical Data**: Fetch up to 20+ years of financial history
- **Beginner-Friendly**: Extensive docstrings and comments explaining financial concepts

## What You Can Do

```python
# Analyze a company's financial health
analyzer = CompanyAnalyzer("AAPL")
metrics = analyzer.get_key_metrics()
# See: profitability, leverage, returns on equity/assets

# Track shareholder returns
shareholder = analyzer.get_shareholder_metrics()
# See: dividends, buybacks, dilution

# Analyze stock performance vs market
performance = analyzer.get_performance_metrics()
# See: returns over various periods, S&P 500 comparison

# Get technical indicators
indicators = analyzer.get_momentum_indicators()
# See: moving averages, RSI, trend analysis

# Compare with competitors
comparison = analyzer.compare_with_competitors(
    competitors=['MSFT', 'GOOGL'],
    metrics=['net_profit_margin', 'roe', 'debt_to_equity']
)
```

## Installation

### From GitHub (Recommended for now)

```bash
# Clone the repository
git clone https://github.com/ztimpe/company-analyzer.git
cd company-analyzer

# Install in development mode
pip install -e .
```

### From PyPI (Coming soon)

```bash
pip install company-analyzer
```

This will install all required dependencies including:
- edgartools (SEC EDGAR data)
- polars (fast data processing)
- duckdb (local caching)
- yfinance (stock prices and market data)

For development:

```bash
pip install -e ".[dev]"
```

## SEC Identity Setup

The SEC requires users to identify themselves when accessing EDGAR data.

### Option 1: Environment Variable (Recommended)

Create a `.env` file in your project root:

```bash
EDGAR_IDENTITY="Your Name your.email@example.com"
```

Then load it in your code:

```python
from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer
analyzer = CompanyAnalyzer("AAPL")
```

### Option 2: Direct Parameter

```python
analyzer = CompanyAnalyzer("AAPL", identity="Your Name your.email@example.com")
```

## Quick Start

```python
from company_analyzer import CompanyAnalyzer

# Initialize analyzer (default: 3 years of data)
analyzer = CompanyAnalyzer("AAPL")

# For more historical data, specify years parameter
analyzer_10y = CompanyAnalyzer("AAPL", years=10)  # Get 10 years of data
analyzer_20y = CompanyAnalyzer("AAPL", years=20)  # Get 20 years of data

# Get company info
info = analyzer.company_info
print(f"{info['name']} - {info['sector']}")

# Get financial statements
income = analyzer.get_income_statement(period='annual')
balance = analyzer.get_balance_sheet(period='annual')
cash_flow = analyzer.get_cash_flow_statement(period='annual')

# Calculate key metrics
metrics = analyzer.get_key_metrics()
latest = metrics[0]
print(f"Net Profit Margin: {latest['net_profit_margin'][0]:.2%}")
print(f"ROE: {latest['roe'][0]:.2%}")
print(f"Debt/Equity: {latest['debt_to_equity'][0]:.2f}x")

# Analyze shareholder returns
shareholder = analyzer.get_shareholder_metrics()
latest = shareholder[0]
print(f"Dividends: ${latest['dividends_paid'][0]:,.0f}")
print(f"Buybacks: ${latest['share_buybacks'][0]:,.0f}")

# Get shares outstanding history
shares = analyzer.get_shares_outstanding(period='quarterly')
print(f"Current shares: {shares['shares_outstanding'][0]:,.0f}")
```

## API Reference

### CompanyAnalyzer

Main class for analyzing companies.

```python
analyzer = CompanyAnalyzer(
    ticker="AAPL",              # Stock ticker (required)
    db_path="~/.company-analyzer/companies.db",  # Cache location
    use_cache=True,             # Use cached data when available
    identity=None,              # SEC identity (or use env var)
    years=3                     # Number of years of historical data (default: 3)
)
```

#### Historical Data (years parameter)

Control how many years of historical data to fetch:

- `years=3` (default): Fast - fetches from latest filing only (3 years)
- `years=10`: Slower - fetches from multiple filings (up to 10 years)
- `years=20`: Slowest - fetches from many filings (up to 20 years)

**Note**: Each SEC 10-K filing contains 3 years of comparative data. To get more years, the library fetches and combines data from multiple older filings. This takes longer but gives you more historical context.

```python
# Quick analysis with recent data
analyzer = CompanyAnalyzer("AAPL", years=3)
metrics = analyzer.get_key_metrics()  # 3 years

# Deep historical analysis
analyzer = CompanyAnalyzer("AAPL", years=15)
metrics = analyzer.get_key_metrics()  # Up to 15 years

# Show revenue trend over time
for i in range(len(metrics)):
    period = metrics['period_end_date'][i]
    revenue = metrics['revenue'][i]
    print(f"{period}: ${revenue/1e9:.1f}B")
```

### Financial Statements

```python
# Get income statement (revenue, expenses, profit)
income = analyzer.get_income_statement(
    period='annual',      # 'annual' or 'quarterly'
    start_date=None,      # Optional: 'YYYY-MM-DD'
    end_date=None         # Optional: 'YYYY-MM-DD'
)

# Get balance sheet (assets, liabilities, equity)
balance = analyzer.get_balance_sheet(period='annual')

# Get cash flow statement (cash in/out)
cash_flow = analyzer.get_cash_flow_statement(period='annual')
```

### Key Metrics

```python
# Calculate financial ratios and metrics
metrics = analyzer.get_key_metrics(period='annual')

# Returns DataFrame with:
# - net_income, revenue, free_cash_flow
# - total_debt, net_debt
# - net_profit_margin, roe, roa, debt_to_equity
```

### Shareholder Metrics

```python
# Analyze shareholder returns
shareholder = analyzer.get_shareholder_metrics(period='annual')

# Returns DataFrame with:
# - dividends_paid, share_buybacks, share_issuance
# - net_shareholder_return, payout_ratio
```

### Stock Data

```python
# Get historical shares outstanding
shares = analyzer.get_shares_outstanding(
    period='quarterly',   # 'quarterly' or 'annual'
    start_date=None,
    end_date=None
)
```

### Stock Performance Analysis

```python
# Get stock performance metrics vs S&P 500
performance = analyzer.get_performance_metrics()

# Returns dictionary with:
# - stock_returns: {1d, 1w, 1m, 3m, 6m, 1y, 5y, since_ipo}
# - sp500_returns: S&P 500 returns for same periods
# - outperformance: difference (positive = beating market)

# Example: Check if beating the market
if performance['outperformance']['1y'] > 0:
    print("Beating S&P 500 this year!")

# Get technical momentum indicators
indicators = analyzer.get_momentum_indicators()

# Returns dictionary with:
# - stock: {current_price, ma_50, ma_200, rsi, trend}
# - sp500: S&P 500 indicators for comparison

# Example: Check if overbought
if indicators['stock']['rsi'] > 70:
    print("Stock may be overbought")
```

### Competitor Comparison

```python
# Compare with competitors
comparison = analyzer.compare_with_competitors(
    competitors=['MSFT', 'GOOGL', 'META'],
    metrics=['net_profit_margin', 'roe', 'debt_to_equity']
)
```

### Market Comparison

```python
from company_analyzer.market_index import MarketIndexProvider

# Initialize market index provider
market = MarketIndexProvider()

# Get S&P 500 returns
returns = market.get_sp500_returns()
print(f"S&P 500 1-year return: {returns['1y']:.2%}")

# Get S&P 500 technical indicators
indicators = market.get_sp500_indicators()
print(f"Current Price: ${indicators['current_price']:.2f}")
print(f"50-day MA: ${indicators['ma_50']:.2f}")
print(f"RSI: {indicators['rsi']:.1f}")
print(f"Trend: {indicators['trend']}")
```

## Caching

Data is automatically cached in a local DuckDB database. Second access is much faster:

```python
# First call: fetches from SEC (slow)
metrics = analyzer.get_key_metrics()

# Second call: reads from cache (fast!)
metrics = analyzer.get_key_metrics()
```

Cache location: `~/.company-analyzer/companies.db`

### Database Locking (Important!)

DuckDB uses file-level locking, which means only ONE process can access the database at a time. This affects you when:

- ✅ Running one script at a time: Works fine
- ✅ Running one Jupyter notebook at a time: Works fine
- ❌ Running a script while a Jupyter notebook is open: **Will fail with "database locked" error**
- ❌ Running multiple Jupyter notebooks: **Will fail**

**Solutions:**

1. **Close Jupyter notebooks** before running scripts (recommended)
2. **Use separate database files** for different workflows:
   ```python
   # In Jupyter notebook
   analyzer = CompanyAnalyzer("AAPL", db_path="./notebook.db")
   
   # In script
   analyzer = CompanyAnalyzer("AAPL", db_path="./script.db")
   ```
3. **Restart the kernel** in your Jupyter notebook to release the lock

The library will give you a clear error message with instructions if you hit this issue.

## Limitations

Some features require external data sources not available from SEC EDGAR:

- **Current stock prices**: ✅ Available via yfinance (included)
- **Stock performance metrics**: ✅ Available via yfinance (included)
- **S&P 500 comparison**: ✅ Available via yfinance (included)
- **Technical indicators**: ✅ Available via yfinance (included)
- **Stock splits**: ⚠ Requires parsing 8-K filings (not yet implemented)

Methods that aren't implemented raise `NotImplementedError` with helpful guidance.

## Examples

See the `examples/` directory for more:

- `test_analyzer.py` - Basic company analysis
- `test_financials.py` - Financial statements
- `test_key_metrics.py` - Key financial metrics
- `test_shareholder_metrics.py` - Shareholder analysis
- `test_shares.py` - Shares outstanding

## Development

Run tests:

```bash
python -m pytest tests/ -v
```

Format code:

```bash
black company_analyzer tests
ruff check company_analyzer tests
```

## Learning Resources

Check `LEARNING_JOURNAL.md` for detailed explanations of:
- Financial concepts (what is ROE, free cash flow, etc.)
- Python patterns used in the library
- How to work with Polars DataFrames
- Common troubleshooting tips

## License

MIT License
