"""
Example: Comparing stock performance against S&P 500

This example shows how to use the MarketIndexProvider to compare
a stock's performance against the broader market.
"""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer.market_index import MarketIndexProvider

print("="*70)
print("S&P 500 MARKET ANALYSIS")
print("="*70)

# Initialize the market index provider
provider = MarketIndexProvider()

# Get S&P 500 returns
print("\n1. S&P 500 Returns (Various Time Horizons)")
print("-"*70)

returns = provider.get_sp500_returns()

print("\nTime Period | Return")
print("------------|--------")
for horizon, ret in returns.items():
    if ret is not None:
        horizon_name = {
            '1d': '1 Day',
            '1w': '1 Week',
            '1m': '1 Month',
            '3m': '3 Months',
            '6m': '6 Months',
            '1y': '1 Year',
            '5y': '5 Years'
        }[horizon]
        print(f"{horizon_name:<11} | {ret:>+7.2%}")

# Get S&P 500 technical indicators
print("\n2. S&P 500 Technical Indicators")
print("-"*70)

indicators = provider.get_sp500_indicators()

print(f"\nCurrent Price: ${indicators['current_price']:.2f}")

if indicators['ma_50']:
    print(f"50-day Moving Average: ${indicators['ma_50']:.2f}")
    price_vs_ma50 = ((indicators['current_price'] - indicators['ma_50']) / indicators['ma_50']) * 100
    print(f"  Price vs MA50: {price_vs_ma50:+.2f}%")

if indicators['ma_200']:
    print(f"200-day Moving Average: ${indicators['ma_200']:.2f}")
    price_vs_ma200 = ((indicators['current_price'] - indicators['ma_200']) / indicators['ma_200']) * 100
    print(f"  Price vs MA200: {price_vs_ma200:+.2f}%")

if indicators['rsi']:
    print(f"\nRSI (Relative Strength Index): {indicators['rsi']:.1f}")
    if indicators['rsi'] > 70:
        print("  ⚠ Overbought - Market may be due for a pullback")
    elif indicators['rsi'] < 30:
        print("  ⚠ Oversold - Market may be due for a bounce")
    else:
        print("  ✓ Neutral - Market is in normal range")

if indicators['trend']:
    print(f"\nOverall Trend: {indicators['trend'].upper()}")
    if indicators['trend'] == 'bullish':
        print("  ✓ Price is above both moving averages (strong uptrend)")
    elif indicators['trend'] == 'bearish':
        print("  ⚠ Price is below both moving averages (strong downtrend)")
    else:
        print("  ~ Mixed signals")

print("\n" + "="*70)
print("Use these metrics to compare your stock's performance!")
print("If your stock returns 15% while S&P 500 returns 10%, you outperformed!")
print("="*70)
