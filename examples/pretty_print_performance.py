"""
Helper functions for pretty-printing performance data in Jupyter notebooks
"""

def print_performance_table(performance_data):
    """
    Pretty print stock performance vs S&P 500 in a nicely formatted table.
    
    Args:
        performance_data: Dictionary returned from analyzer.get_performance_metrics()
    
    Example:
        from company_analyzer import CompanyAnalyzer
        analyzer = CompanyAnalyzer("AAPL")
        perf = analyzer.get_performance_metrics()
        print_performance_table(perf)
    """
    print("\nStock Returns vs S&P 500:")
    
    # Print header with fixed column widths
    # {:<12} means left-aligned, 12 characters wide
    # {:>10} means right-aligned, 10 characters wide
    print(f"{'Period':<12} {'Stock':>10} {'S&P 500':>10} {'Outperformance':>15}")
    print("-" * 50)
    
    # Define horizon names for display
    horizon_names = {
        '1d': '1 Day',
        '1w': '1 Week',
        '1m': '1 Month',
        '3m': '3 Months',
        '6m': '6 Months',
        '1y': '1 Year',
        '5y': '5 Years',
        'since_ipo': 'Since IPO'
    }
    
    # Iterate through each time horizon
    for horizon in ['1d', '1w', '1m', '3m', '6m', '1y', '5y', 'since_ipo']:
        stock_ret = performance_data['stock_returns'].get(horizon)
        sp500_ret = performance_data['sp500_returns'].get(horizon)
        outperf = performance_data['outperformance'].get(horizon)
        
        if stock_ret is not None:
            horizon_name = horizon_names[horizon]
            
            # Format the values
            # {:.2%} formats as percentage with 2 decimal places
            stock_str = f"{stock_ret:>9.2%}"
            sp500_str = f"{sp500_ret:>9.2%}" if sp500_ret else "      N/A"
            outperf_str = f"{outperf:>+14.2%}" if outperf else "           N/A"
            
            # Add checkmark or X based on performance
            status = ""
            if outperf is not None:
                status = " ✓" if outperf > 0 else " ✗"
            
            # Print the row
            print(f"{horizon_name:<12} {stock_str} {sp500_str} {outperf_str}{status}")


def print_indicators_table(indicators_data):
    """
    Pretty print momentum indicators in a formatted table.
    
    Args:
        indicators_data: Dictionary returned from analyzer.get_momentum_indicators()
    
    Example:
        from company_analyzer import CompanyAnalyzer
        analyzer = CompanyAnalyzer("AAPL")
        indicators = analyzer.get_momentum_indicators()
        print_indicators_table(indicators)
    """
    stock = indicators_data['stock']
    
    print("\nStock Momentum Indicators:")
    print("-" * 50)
    
    print(f"Current Price: ${stock['current_price']:.2f}")
    
    if stock['ma_50']:
        price_vs_ma50 = ((stock['current_price'] - stock['ma_50']) / stock['ma_50']) * 100
        print(f"50-day MA:     ${stock['ma_50']:.2f} ({price_vs_ma50:+.2f}%)")
    
    if stock['ma_200']:
        price_vs_ma200 = ((stock['current_price'] - stock['ma_200']) / stock['ma_200']) * 100
        print(f"200-day MA:    ${stock['ma_200']:.2f} ({price_vs_ma200:+.2f}%)")
    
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


def print_metrics_comparison(comparison_df):
    """
    Pretty print competitor comparison DataFrame.
    
    Args:
        comparison_df: Polars DataFrame from analyzer.compare_with_competitors()
    
    Example:
        from company_analyzer import CompanyAnalyzer
        analyzer = CompanyAnalyzer("AAPL")
        comparison = analyzer.compare_with_competitors(
            competitors=['MSFT', 'GOOGL'],
            metrics=['net_profit_margin', 'roe', 'debt_to_equity']
        )
        print_metrics_comparison(comparison)
    """
    print("\nCompetitor Comparison:")
    print("-" * 80)
    
    # Print header
    print(f"{'Ticker':<8}", end="")
    for col in comparison_df.columns:
        if col != 'ticker':
            # Format column name nicely
            col_name = col.replace('_', ' ').title()
            print(f"{col_name:>15}", end="")
    print()
    print("-" * 80)
    
    # Print each row
    for i in range(len(comparison_df)):
        ticker = comparison_df['ticker'][i]
        print(f"{ticker:<8}", end="")
        
        for col in comparison_df.columns:
            if col != 'ticker':
                value = comparison_df[col][i]
                
                if value is None:
                    print(f"{'N/A':>15}", end="")
                elif col in ['net_profit_margin', 'roe', 'roa']:
                    # Format as percentage
                    print(f"{value:>14.2%}", end="")
                elif col in ['debt_to_equity']:
                    # Format as ratio
                    print(f"{value:>13.2f}x", end="")
                else:
                    # Format as large number with commas
                    print(f"${value:>13,.0f}", end="")
        print()


# Example usage in Jupyter notebook
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    from company_analyzer import CompanyAnalyzer
    
    # Create analyzer
    analyzer = CompanyAnalyzer("AAPL", years=10)
    
    # Get and print performance metrics
    print("="*70)
    print("PERFORMANCE ANALYSIS")
    print("="*70)
    
    perf = analyzer.get_performance_metrics()
    print_performance_table(perf)
    
    # Get and print momentum indicators
    print("\n" + "="*70)
    print("MOMENTUM INDICATORS")
    print("="*70)
    
    indicators = analyzer.get_momentum_indicators()
    print_indicators_table(indicators)
    
    # Get and print competitor comparison
    print("\n" + "="*70)
    print("COMPETITOR COMPARISON")
    print("="*70)
    
    comparison = analyzer.compare_with_competitors(
        competitors=['MSFT', 'GOOGL'],
        metrics=['revenue', 'net_profit_margin', 'roe', 'debt_to_equity']
    )
    print_metrics_comparison(comparison)
