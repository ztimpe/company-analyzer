# Competitor Analysis: Adobe (ADBE) vs ICF (ICFI) vs Booz Allen (BAH)

This guide shows how to perform a comprehensive competitive analysis comparing Adobe with ICF International and Booz Allen Hamilton using the Company Analyzer library.

## Setup

```python
from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer
import polars as pl
```

## 1. Initialize Analyzers for Each Company

```python
# Create analyzer for each company
adobe = CompanyAnalyzer("ADBE")
icf = CompanyAnalyzer("ICFI")
bah = CompanyAnalyzer("BAH")

print("Analyzing three companies:")
print(f"1. {adobe.company_info['name']}")
print(f"2. {icf.company_info['name']}")
print(f"3. {bah.company_info['name']}")
```

## 2. Compare Company Profiles

```python
# Get basic company information
companies = [
    ("ADBE", adobe.company_info),
    ("ICFI", icf.company_info),
    ("BAH", bah.company_info)
]

print("\n=== COMPANY PROFILES ===\n")
for ticker, info in companies:
    print(f"{ticker} - {info['name']}")
    print(f"  Sector: {info['sector']}")
    print(f"  Industry: {info['industry']}")
    print()
```

## 3. Compare Key Financial Metrics

```python
# Use the built-in comparison method
comparison = adobe.compare_with_competitors(
    competitors=['ICFI', 'BAH'],
    metrics=[
        'revenue',
        'net_income',
        'free_cash_flow',
        'net_profit_margin',
        'roe',
        'roa',
        'debt_to_equity'
    ]
)

print("\n=== KEY METRICS COMPARISON ===\n")
print(comparison)

# Analyze the results
print("\n=== ANALYSIS ===\n")

# Find best net profit margin
best_margin_idx = comparison['net_profit_margin'].arg_max()
best_margin_ticker = comparison['ticker'][best_margin_idx]
best_margin_value = comparison['net_profit_margin'][best_margin_idx]
print(f"Highest Net Profit Margin: {best_margin_ticker} ({best_margin_value:.2%})")

# Find best ROE
best_roe_idx = comparison['roe'].arg_max()
best_roe_ticker = comparison['ticker'][best_roe_idx]
best_roe_value = comparison['roe'][best_roe_idx]
print(f"Highest ROE: {best_roe_ticker} ({best_roe_value:.2%})")

# Find lowest debt/equity
lowest_debt_idx = comparison['debt_to_equity'].arg_min()
lowest_debt_ticker = comparison['ticker'][lowest_debt_idx]
lowest_debt_value = comparison['debt_to_equity'][lowest_debt_idx]
print(f"Lowest Debt/Equity: {lowest_debt_ticker} ({lowest_debt_value:.2f}x)")
```

## 4. Compare Revenue Trends

```python
print("\n=== REVENUE TRENDS ===\n")

# Get income statements for each company
adobe_income = adobe.get_income_statement(period='annual')
icf_income = icf.get_income_statement(period='annual')
bah_income = bah.get_income_statement(period='annual')

# Extract revenue for each company
def get_revenue_trend(analyzer, name):
    metrics = analyzer.get_key_metrics(period='annual')
    # Get last 3 years
    recent = metrics.head(3)
    
    print(f"{name} Revenue Trend:")
    for i in range(len(recent)):
        period = recent['period_end_date'][i]
        revenue = recent['revenue'][i]
        print(f"  {period}: ${revenue:,.0f}")
    
    # Calculate growth
    if len(recent) >= 2:
        latest = recent['revenue'][0]
        previous = recent['revenue'][1]
        growth = ((latest - previous) / previous) * 100
        print(f"  YoY Growth: {growth:.1f}%")
    print()

get_revenue_trend(adobe, "Adobe (ADBE)")
get_revenue_trend(icf, "ICF (ICFI)")
get_revenue_trend(bah, "Booz Allen (BAH)")
```

## 5. Compare Profitability Over Time

```python
print("\n=== PROFITABILITY TRENDS ===\n")

def analyze_profitability(analyzer, name):
    metrics = analyzer.get_key_metrics(period='annual')
    recent = metrics.head(3)
    
    print(f"{name}:")
    print("  Year | Net Margin | ROE    | ROA")
    print("  -----|------------|--------|--------")
    
    for i in range(len(recent)):
        period = recent['period_end_date'][i]
        margin = recent['net_profit_margin'][i]
        roe = recent['roe'][i]
        roa = recent['roa'][i]
        
        # Extract year from period
        year = period.split('-')[0] if isinstance(period, str) else str(period.year)
        
        print(f"  {year} | {margin:>9.1%} | {roe:>5.1%} | {roa:>5.1%}")
    print()

analyze_profitability(adobe, "Adobe (ADBE)")
analyze_profitability(icf, "ICF (ICFI)")
analyze_profitability(bah, "Booz Allen (BAH)")
```

## 6. Compare Shareholder Returns

```python
print("\n=== SHAREHOLDER RETURNS ===\n")

def analyze_shareholder_returns(analyzer, name):
    shareholder = analyzer.get_shareholder_metrics(period='annual')
    latest = shareholder[0]
    
    print(f"{name}:")
    print(f"  Dividends Paid: ${latest['dividends_paid'][0]:,.0f}")
    print(f"  Share Buybacks: ${latest['share_buybacks'][0]:,.0f}")
    print(f"  Share Issuance: ${latest['share_issuance'][0]:,.0f}")
    print(f"  Net Shareholder Return: ${latest['net_shareholder_return'][0]:,.0f}")
    
    if latest['payout_ratio'][0] is not None:
        print(f"  Payout Ratio: {latest['payout_ratio'][0]:.1%}")
    
    # Analyze shareholder friendliness
    buybacks = latest['share_buybacks'][0] or 0
    issuance = latest['share_issuance'][0] or 0
    
    if buybacks > 0 and issuance == 0:
        print(f"  ✓ Shareholder-friendly: Buying back shares")
    elif issuance > buybacks:
        print(f"  ⚠ Diluting shareholders: Issuing more than buying back")
    
    print()

analyze_shareholder_returns(adobe, "Adobe (ADBE)")
analyze_shareholder_returns(icf, "ICF (ICFI)")
analyze_shareholder_returns(bah, "Booz Allen (BAH)")
```

## 7. Compare Share Count Trends (Dilution Analysis)

```python
print("\n=== SHARE COUNT TRENDS ===\n")

def analyze_share_dilution(analyzer, name):
    shares = analyzer.get_shares_outstanding(period='annual')
    
    if len(shares) >= 2:
        latest = shares['shares_outstanding'][0]
        oldest = shares['shares_outstanding'][-1]
        change = latest - oldest
        pct_change = (change / oldest) * 100
        
        print(f"{name}:")
        print(f"  Latest: {latest:,.0f} shares")
        print(f"  Oldest: {oldest:,.0f} shares")
        print(f"  Change: {change:,.0f} shares ({pct_change:.1f}%)")
        
        if pct_change < 0:
            print(f"  ✓ Reducing share count (buybacks)")
        else:
            print(f"  ⚠ Increasing share count (dilution)")
        print()

analyze_share_dilution(adobe, "Adobe (ADBE)")
analyze_share_dilution(icf, "ICF (ICFI)")
analyze_share_dilution(bah, "Booz Allen (BAH)")
```

## 8. Compare Financial Health (Debt & Cash)

```python
print("\n=== FINANCIAL HEALTH ===\n")

def analyze_financial_health(analyzer, name):
    metrics = analyzer.get_key_metrics(period='annual')
    latest = metrics[0]
    
    print(f"{name}:")
    print(f"  Total Debt: ${latest['total_debt'][0]:,.0f}")
    print(f"  Cash: ${latest['cash'][0]:,.0f}")
    print(f"  Net Debt: ${latest['net_debt'][0]:,.0f}")
    print(f"  Debt/Equity: {latest['debt_to_equity'][0]:.2f}x")
    
    # Assess health
    debt_to_equity = latest['debt_to_equity'][0]
    if debt_to_equity < 0.5:
        print(f"  ✓ Conservative leverage")
    elif debt_to_equity < 1.0:
        print(f"  ✓ Moderate leverage")
    elif debt_to_equity < 2.0:
        print(f"  ⚠ High leverage")
    else:
        print(f"  ⚠ Very high leverage")
    
    print()

analyze_financial_health(adobe, "Adobe (ADBE)")
analyze_financial_health(icf, "ICF (ICFI)")
analyze_financial_health(bah, "Booz Allen (BAH)")
```

## 9. Compare Free Cash Flow Generation

```python
print("\n=== FREE CASH FLOW ANALYSIS ===\n")

def analyze_cash_flow(analyzer, name):
    metrics = analyzer.get_key_metrics(period='annual')
    recent = metrics.head(3)
    
    print(f"{name}:")
    
    # Show FCF trend
    for i in range(len(recent)):
        period = recent['period_end_date'][i]
        fcf = recent['free_cash_flow'][i]
        revenue = recent['revenue'][i]
        
        year = period.split('-')[0] if isinstance(period, str) else str(period.year)
        
        if fcf is not None and revenue is not None:
            fcf_margin = (fcf / revenue) * 100
            print(f"  {year}: ${fcf:,.0f} ({fcf_margin:.1f}% of revenue)")
        else:
            print(f"  {year}: Data not available")
    
    print()

analyze_cash_flow(adobe, "Adobe (ADBE)")
analyze_cash_flow(icf, "ICF (ICFI)")
analyze_cash_flow(bah, "Booz Allen (BAH)")
```

## 10. Summary Scorecard

```python
print("\n=== SUMMARY SCORECARD ===\n")

def create_scorecard(comparison_df):
    """Create a simple scorecard showing who wins in each category."""
    
    metrics_to_score = {
        'net_profit_margin': 'higher',
        'roe': 'higher',
        'roa': 'higher',
        'debt_to_equity': 'lower',
        'free_cash_flow': 'higher'
    }
    
    scores = {ticker: 0 for ticker in comparison_df['ticker']}
    
    print("Category                | Winner")
    print("------------------------|------------------")
    
    for metric, direction in metrics_to_score.items():
        if metric in comparison_df.columns:
            if direction == 'higher':
                winner_idx = comparison_df[metric].arg_max()
            else:
                winner_idx = comparison_df[metric].arg_min()
            
            winner = comparison_df['ticker'][winner_idx]
            value = comparison_df[metric][winner_idx]
            scores[winner] += 1
            
            # Format metric name
            metric_name = metric.replace('_', ' ').title()
            print(f"{metric_name:<23} | {winner}")
    
    print("\n=== OVERALL SCORES ===\n")
    for ticker, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        print(f"{ticker}: {score} points")

create_scorecard(comparison)
```

## Complete Example Script

Here's the complete script you can run:

```python
"""
Complete competitor analysis: Adobe vs ICF vs Booz Allen Hamilton
"""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Initialize
print("Initializing analyzers...")
adobe = CompanyAnalyzer("ADBE")
icf = CompanyAnalyzer("ICFI")
bah = CompanyAnalyzer("BAH")

# 1. Company Profiles
print("\n" + "="*60)
print("COMPANY PROFILES")
print("="*60)
for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    info = analyzer.company_info
    print(f"\n{ticker}: {info['name']}")
    print(f"  Sector: {info['sector']}")
    print(f"  Industry: {info['industry']}")

# 2. Key Metrics Comparison
print("\n" + "="*60)
print("KEY METRICS COMPARISON")
print("="*60)
comparison = adobe.compare_with_competitors(
    competitors=['ICFI', 'BAH'],
    metrics=['revenue', 'net_income', 'net_profit_margin', 'roe', 'debt_to_equity']
)
print(comparison)

# 3. Shareholder Returns
print("\n" + "="*60)
print("SHAREHOLDER RETURNS")
print("="*60)
for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    shareholder = analyzer.get_shareholder_metrics(period='annual')
    latest = shareholder[0]
    print(f"\n{ticker}:")
    print(f"  Dividends: ${latest['dividends_paid'][0]:,.0f}")
    print(f"  Buybacks: ${latest['share_buybacks'][0]:,.0f}")
    print(f"  Net Return: ${latest['net_shareholder_return'][0]:,.0f}")

# 4. Financial Health
print("\n" + "="*60)
print("FINANCIAL HEALTH")
print("="*60)
for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    metrics = analyzer.get_key_metrics(period='annual')
    latest = metrics[0]
    print(f"\n{ticker}:")
    print(f"  Debt/Equity: {latest['debt_to_equity'][0]:.2f}x")
    print(f"  Net Debt: ${latest['net_debt'][0]:,.0f}")
    print(f"  Free Cash Flow: ${latest['free_cash_flow'][0]:,.0f}")

print("\n" + "="*60)
print("ANALYSIS COMPLETE")
print("="*60)
```

## Running the Analysis

Save the complete script as `compare_companies.py` and run:

```bash
python compare_companies.py
```

The first run will fetch data from SEC EDGAR (takes a minute). Subsequent runs will be much faster thanks to caching!

## Tips

1. **First run is slow**: Data is fetched from SEC EDGAR
2. **Second run is fast**: Data is cached locally
3. **Customize metrics**: Add or remove metrics from the comparison
4. **Change time periods**: Use `period='quarterly'` for more granular data
5. **Export results**: Save comparison DataFrame to CSV:
   ```python
   comparison.write_csv('competitor_comparison.csv')
   ```

## Next Steps

- Add more competitors to the analysis
- Create visualizations with matplotlib or plotly
- Track metrics over time
- Set up alerts for significant changes
- Export to Excel for presentations
