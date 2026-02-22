"""Test script for MarketIndexProvider - demonstrates S&P 500 comparison."""

from company_analyzer import MarketIndexProvider

# Create market index provider
print("Creating MarketIndexProvider...")
provider = MarketIndexProvider()

print("\n=== S&P 500 Returns ===")
print("This feature requires external data sources (not available from SEC EDGAR)")
print("\nTrying to get S&P 500 returns...")

try:
    returns = provider.get_sp500_returns()
    print(returns)
except NotImplementedError as e:
    print(f"\n✗ NotImplementedError (expected):")
    print(f"\n{e}")

print("\n\n=== S&P 500 Technical Indicators ===")
print("Trying to get S&P 500 indicators...")

try:
    indicators = provider.get_sp500_indicators()
    print(indicators)
except NotImplementedError as e:
    print(f"\n✗ NotImplementedError (expected):")
    print(f"\n{e}")

print("\n\n=== Summary ===")
print("The MarketIndexProvider class is implemented but requires external data sources.")
print("See the error messages above for recommended implementation approaches.")
print("\nFor a working implementation, consider:")
print("  1. yfinance package (easiest, free)")
print("  2. Alpha Vantage API (free tier)")
print("  3. IEX Cloud API (free tier)")
print("  4. Polygon.io API (paid)")
