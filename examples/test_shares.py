"""Test script for shares outstanding data."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Create analyzer for Apple
print("Creating analyzer for AAPL...")
analyzer = CompanyAnalyzer("AAPL")

# Get shares outstanding (quarterly)
print("\n--- Shares Outstanding (Quarterly) ---")
shares = analyzer.get_shares_outstanding(period='quarterly')

print(f"Shape: {shares.shape[0]} periods x {shares.shape[1]} columns")
print(f"Columns: {shares.columns}")

# Show recent data
print("\n=== Most Recent 5 Periods ===")
print(shares.head(5))

# Calculate change over time
print("\n=== Share Count Trend ===")
latest_shares = shares['shares_outstanding'][0]
oldest_shares = shares['shares_outstanding'][-1]
change = latest_shares - oldest_shares
pct_change = (change / oldest_shares) * 100

print(f"Latest (Q1 2026): {latest_shares:,.0f} shares")
print(f"Oldest in data: {oldest_shares:,.0f} shares")
print(f"Change: {change:,.0f} shares ({pct_change:.1f}%)")

if change < 0:
    print("✓ Shares are DECREASING (buybacks - good for shareholders!)")
else:
    print("⚠ Shares are INCREASING (dilution - reduces ownership %)")

# Get annual data
print("\n\n--- Shares Outstanding (Annual) ---")
shares_annual = analyzer.get_shares_outstanding(period='annual')
print(f"Shape: {shares_annual.shape[0]} periods x {shares_annual.shape[1]} columns")
print("\n=== Annual Data ===")
print(shares_annual.head(5))

print("\n✓ Shares outstanding data retrieved successfully!")
print("\nThe data has been cached. Run this script again to see how fast it is!")
