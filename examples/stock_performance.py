"""
Example: Analyzing stock performance and momentum

This example shows how to analyze a stock's price performance
and technical indicators.
"""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

print("="*70)
print("STOCK PERFORMANCE ANALYSIS")
print("="*70)

# Initialize analyzer with 10 years of data
# Note: If you get a "database locked" error, you have a Jupyter notebook open
# using the same database. Either close the notebook or use a different db_path:
# analyzer = CompanyAnalyzer(ticker, years=10, db_path="./temp.db")
ticker = "ICFI"
analyzer = CompanyAnalyzer(ticker, years=10)

print(f"\nAnalyzing: {analyzer.company_info['name']} ({ticker})")

# 1. Performance Metrics
print("\n" + "="*70)
print("1. PERFORMANCE METRICS")
print("="*70)

perf = analyzer.get_performance_metrics()

print("\nStock Returns vs S&P 500:")
print(f"{'Period':<12} {'Stock':>10} {'S&P 500':>10} {'Outperformance':>15}")
print("-" * 50)

for horizon in ['1d', '1w', '1m', '3m', '6m', '1y', '5y', 'since_ipo']:
    stock_ret = perf['stock_returns'].get(horizon)
    sp500_ret = perf['sp500_returns'].get(horizon)
    outperf = perf['outperformance'].get(horizon)
    
    if stock_ret is not None:
        horizon_name = {
            '1d': '1 Day',
            '1w': '1 Week',
            '1m': '1 Month',
            '3m': '3 Months',
            '6m': '6 Months',
            '1y': '1 Year',
            '5y': '5 Years',
            'since_ipo': 'Since IPO'
        }[horizon]
        
        sp500_str = f"{sp500_ret:>9.2%}" if sp500_ret else "      N/A"
        outperf_str = f"{outperf:>+14.2%}" if outperf else "           N/A"
        
        status = ""
        if outperf is not None:
            status = " ✓" if outperf > 0 else " ✗"
        
        print(f"{horizon_name:<12} {stock_ret:>9.2%} {sp500_str} {outperf_str}{status}")

# 2. Momentum Indicators
print("\n" + "="*70)
print("2. MOMENTUM INDICATORS")
print("="*70)

indicators = analyzer.get_momentum_indicators()
stock = indicators['stock']

print(f"\nCurrent Price: ${stock['current_price']:.2f}")

if stock['ma_50']:
    price_vs_ma50 = ((stock['current_price'] - stock['ma_50']) / stock['ma_50']) * 100
    print(f"50-day MA: ${stock['ma_50']:.2f} ({price_vs_ma50:+.2f}%)")

if stock['ma_200']:
    price_vs_ma200 = ((stock['current_price'] - stock['ma_200']) / stock['ma_200']) * 100
    print(f"200-day MA: ${stock['ma_200']:.2f} ({price_vs_ma200:+.2f}%)")

if stock['rsi']:
    print(f"\nRSI: {stock['rsi']:.1f}")
    if stock['rsi'] > 70:
        print("  ⚠ Overbought - Stock may be due for a pullback")
    elif stock['rsi'] < 30:
        print("  ⚠ Oversold - Stock may be due for a bounce")
    else:
        print("  ✓ Neutral - Stock is in normal range")

if stock['trend']:
    print(f"\nTrend: {stock['trend'].upper()}")
    if stock['trend'] == 'bullish':
        print("  ✓ Price is above both moving averages (strong uptrend)")
    elif stock['trend'] == 'bearish':
        print("  ⚠ Price is below both moving averages (strong downtrend)")
    else:
        print("  ~ Mixed signals")

# 3. Market Comparison
print("\n" + "="*70)
print("3. MARKET COMPARISON")
print("="*70)

if indicators['sp500']:
    sp500 = indicators['sp500']
    
    print(f"\nS&P 500 Current: ${sp500['current_price']:.2f}")
    print(f"S&P 500 Trend: {sp500['trend']}")
    
    # Compare trends
    print("\nTrend Analysis:")
    if stock['trend'] == sp500['trend']:
        print(f"  ✓ Stock and market are both {stock['trend']}")
    else:
        print(f"  ⚠ Stock is {stock['trend']}, but market is {sp500['trend']}")

# 4. Summary
print("\n" + "="*70)
print("4. INVESTMENT SUMMARY")
print("="*70)

# Calculate average outperformance
outperfs = [v for v in perf['outperformance'].values() if v is not None and v != perf['outperformance'].get('since_ipo')]
if outperfs:
    avg_outperf = sum(outperfs) / len(outperfs)
    
    print(f"\nAverage Outperformance: {avg_outperf:+.2%}")
    
    if avg_outperf > 0.05:  # 5%
        print("  ✓ Strong outperformer - Consistently beating the market")
    elif avg_outperf > 0:
        print("  ✓ Modest outperformer - Slightly beating the market")
    elif avg_outperf > -0.05:
        print("  ~ Slight underperformer - Close to market performance")
    else:
        print("  ✗ Underperformer - Lagging the market")

print("\n" + "="*70)
print("Note: Past performance does not guarantee future results!")
print("="*70)
