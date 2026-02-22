# Quick Start Guide

Get up and running with Company Analyzer in 5 minutes!

## Installation

```bash
git clone https://github.com/ztimpe/company-analyzer.git
cd company-analyzer
pip install -e .
```

## Setup SEC Identity

```bash
echo 'EDGAR_IDENTITY="Your Name your.email@example.com"' > .env
```

## Basic Usage

```python
from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Initialize analyzer
analyzer = CompanyAnalyzer("AAPL")

# Get company info
info = analyzer.company_info
print(f"{info['name']} - {info['sector']}")

# Get key metrics
metrics = analyzer.get_key_metrics()
print(f"Net Profit Margin: {metrics['net_profit_margin'][0]:.2%}")
print(f"ROE: {metrics['roe'][0]:.2%}")

# Get stock performance
perf = analyzer.get_performance_metrics()
print(f"1-year return: {perf['stock_returns']['1y']:.2%}")
print(f"vs S&P 500: {perf['outperformance']['1y']:+.2%}")
```

## Common Tasks

### Analyze Multiple Years

```python
# Get 10 years of historical data
analyzer = CompanyAnalyzer("AAPL", years=10)
metrics = analyzer.get_key_metrics()
```

### Compare with Competitors

```python
comparison = analyzer.compare_with_competitors(
    competitors=['MSFT', 'GOOGL'],
    metrics=['net_profit_margin', 'roe', 'debt_to_equity']
)
print(comparison)
```

### Check Shareholder Returns

```python
shareholder = analyzer.get_shareholder_metrics()
print(f"Dividends: ${shareholder['dividends_paid'][0]:,.0f}")
print(f"Buybacks: ${shareholder['share_buybacks'][0]:,.0f}")
```

### Get Technical Indicators

```python
indicators = analyzer.get_momentum_indicators()
stock = indicators['stock']
print(f"Current Price: ${stock['current_price']:.2f}")
print(f"RSI: {stock['rsi']:.1f}")
print(f"Trend: {stock['trend']}")
```

## Examples

Check out the `examples/` directory for more:
- `test_analyzer.py` - Basic analysis
- `stock_performance.py` - Performance metrics
- `historical_analysis.py` - Multi-year analysis
- `jupyter_pretty_print_example.ipynb` - Jupyter notebook example

## Troubleshooting

**Database locked error?**
- Close any Jupyter notebooks using the database
- Or use: `CompanyAnalyzer("AAPL", db_path="./temp.db")`

**No module named 'company_analyzer'?**
- Make sure you ran `pip install -e .`
- Activate your virtual environment

**SEC identity error?**
- Create a `.env` file with your EDGAR_IDENTITY
- Or pass `identity="Name email@example.com"` to CompanyAnalyzer

## Learn More

- [Full Documentation](README.md)
- [Setup Guide](SETUP.md)
- [Financial Concepts](LEARNING_JOURNAL.md)
- [Contributing](CONTRIBUTING.md)

Happy analyzing! 📊
