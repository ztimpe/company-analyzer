"""Test script for shareholder metrics."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Create analyzer for Apple
print("Creating analyzer for AAPL...")
analyzer = CompanyAnalyzer("AAPL")

# Get shareholder metrics
print("\n--- Shareholder Metrics (Annual) ---")
metrics = analyzer.get_shareholder_metrics(period='annual')

print(f"Shape: {metrics.shape[0]} periods x {metrics.shape[1]} columns")
print(f"Columns: {metrics.columns}")

# Show most recent period
print("\n=== Most Recent Period ===")
latest = metrics[0]
print(f"Period: {latest['period_end_date'][0]}")
print(f"\nShareholder Returns:")
print(f"  Dividends Paid: ${latest['dividends_paid'][0]:,.0f}")
print(f"  Share Buybacks: ${latest['share_buybacks'][0]:,.0f}")
print(f"  Share Issuance: ${latest['share_issuance'][0]:,.0f}")
print(f"  Net Shareholder Return: ${latest['net_shareholder_return'][0]:,.0f}")

print(f"\nRatios:")
if latest['payout_ratio'][0] is not None:
    print(f"  Payout Ratio: {latest['payout_ratio'][0]:.1%}")
else:
    print(f"  Payout Ratio: N/A")

print(f"\nFor Reference:")
print(f"  Net Income: ${latest['net_income'][0]:,.0f}")

# Show trend
print("\n=== Trend Over Last 3 Years ===")
print(metrics.head(3)[['period_end_date', 'dividends_paid', 'share_buybacks', 'net_shareholder_return']])

# Analysis
print("\n=== Analysis ===")
total_buybacks = metrics['share_buybacks'].sum()
total_dividends = metrics['dividends_paid'].sum()
total_issuance = metrics['share_issuance'].sum()

print(f"Total buybacks (all periods): ${total_buybacks:,.0f}")
print(f"Total dividends (all periods): ${total_dividends:,.0f}")
print(f"Total issuance (all periods): ${total_issuance:,.0f}")

if total_buybacks > 0 and total_issuance == 0:
    print("\n✓ Shareholder-friendly! Buying back shares with no dilution.")
elif total_buybacks > total_issuance:
    print("\n✓ Net shareholder-friendly. Buybacks exceed issuance.")
else:
    print("\n⚠ Check dilution. Issuance may be offsetting buybacks.")

print("\n✓ Shareholder metrics calculated successfully!")
