"""Test script for key metrics - demonstrates calculating financial ratios."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Create analyzer for Apple
print("Creating analyzer for AAPL...")
analyzer = CompanyAnalyzer("AAPL")

# Get key metrics
print("\n--- Key Metrics (Annual) ---")
print("Calculating metrics from financial statements...")
metrics = analyzer.get_key_metrics(period='annual')

print(f"\nShape: {metrics.shape[0]} periods x {metrics.shape[1]} metrics")
print(f"\nColumns: {metrics.columns}")

# Show the most recent period
print("\n=== Most Recent Period ===")
latest = metrics[0]
print(f"Period: {latest['period_end_date'][0]}")
print(f"\nCore Metrics:")
print(f"  Revenue: ${latest['revenue'][0]:,.0f}")
print(f"  Net Income: ${latest['net_income'][0]:,.0f}")
print(f"  Free Cash Flow: ${latest['free_cash_flow'][0]:,.0f}")
print(f"  Total Debt: ${latest['total_debt'][0]:,.0f}")
print(f"  Net Debt: ${latest['net_debt'][0]:,.0f}")

print(f"\nProfitability Ratios:")
print(f"  Net Profit Margin: {latest['net_profit_margin'][0]:.2%}")
print(f"  ROE (Return on Equity): {latest['roe'][0]:.2%}")
print(f"  ROA (Return on Assets): {latest['roa'][0]:.2%}")

print(f"\nLeverage:")
print(f"  Debt to Equity: {latest['debt_to_equity'][0]:.2f}x")

# Show trend over time
print("\n=== Trend Over Last 3 Years ===")
print(metrics.head(3)[['period_end_date', 'revenue', 'net_income', 'net_profit_margin', 'roe']])

print("\n✓ Key metrics calculated successfully!")
