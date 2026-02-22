"""My custom company analysis."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Analyze Apple
print("Analyzing Apple...")
apple = CompanyAnalyzer("AAPL")

# Get key metrics
metrics = apple.get_key_metrics()
latest = metrics[0]

print(f"\nApple Financial Metrics:")
print(f"Net Profit Margin: {latest['net_profit_margin'][0]:.2%}")
print(f"ROE: {latest['roe'][0]:.2%}")
print(f"Free Cash Flow: ${latest['free_cash_flow'][0]:,.0f}")

# Compare with Microsoft
print("\n\nComparing Apple vs Microsoft...")
comparison = apple.compare_with_competitors(
    competitors=['MSFT'],
    metrics=['net_profit_margin', 'roe', 'debt_to_equity']
)
print(comparison)

print("\n✓ Done!")
