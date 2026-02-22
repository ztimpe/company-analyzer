"""
Complete competitor analysis: Adobe (ADBE) vs ICF (ICFI) vs Booz Allen (BAH)
"""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

print("="*70)
print("COMPETITOR ANALYSIS: Adobe vs ICF vs Booz Allen Hamilton")
print("="*70)

# Initialize
print("\nInitializing analyzers...")
adobe = CompanyAnalyzer("ADBE")
icf = CompanyAnalyzer("ICFI")
bah = CompanyAnalyzer("BAH")

# 1. Company Profiles
print("\n" + "="*70)
print("1. COMPANY PROFILES")
print("="*70)
for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    info = analyzer.company_info
    print(f"\n{ticker}: {info['name']}")
    print(f"  Sector: {info['sector']}")
    print(f"  Industry: {info['industry']}")

# 2. Key Metrics Comparison
print("\n" + "="*70)
print("2. KEY METRICS COMPARISON")
print("="*70)
print("\nFetching financial data...")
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
print("\n", comparison)

# Analysis
print("\n--- Winners by Category ---")
best_margin_idx = comparison['net_profit_margin'].arg_max()
print(f"Highest Net Profit Margin: {comparison['ticker'][best_margin_idx]} ({comparison['net_profit_margin'][best_margin_idx]:.2%})")

best_roe_idx = comparison['roe'].arg_max()
print(f"Highest ROE: {comparison['ticker'][best_roe_idx]} ({comparison['roe'][best_roe_idx]:.2%})")

lowest_debt_idx = comparison['debt_to_equity'].arg_min()
print(f"Lowest Debt/Equity: {comparison['ticker'][lowest_debt_idx]} ({comparison['debt_to_equity'][lowest_debt_idx]:.2f}x)")

# 3. Revenue Trends
print("\n" + "="*70)
print("3. REVENUE TRENDS (Last 3 Years)")
print("="*70)

for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    metrics = analyzer.get_key_metrics(period='annual')
    recent = metrics.head(3)
    
    print(f"\n{ticker}:")
    for i in range(len(recent)):
        period = recent['period_end_date'][i]
        revenue = recent['revenue'][i]
        print(f"  {period}: ${revenue:,.0f}")
    
    if len(recent) >= 2:
        latest = recent['revenue'][0]
        previous = recent['revenue'][1]
        growth = ((latest - previous) / previous) * 100
        print(f"  YoY Growth: {growth:+.1f}%")

# 4. Profitability Trends
print("\n" + "="*70)
print("4. PROFITABILITY TRENDS")
print("="*70)

for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    metrics = analyzer.get_key_metrics(period='annual')
    recent = metrics.head(3)
    
    print(f"\n{ticker}:")
    print("  Year | Net Margin | ROE    | ROA")
    print("  -----|------------|--------|--------")
    
    for i in range(len(recent)):
        period = recent['period_end_date'][i]
        margin = recent['net_profit_margin'][i]
        roe = recent['roe'][i]
        roa = recent['roa'][i]
        
        year = period.split('-')[0] if isinstance(period, str) else str(period.year)
        
        # Handle None values
        margin_str = f"{margin:>9.1%}" if margin is not None else "      N/A"
        roe_str = f"{roe:>5.1%}" if roe is not None else "  N/A"
        roa_str = f"{roa:>5.1%}" if roa is not None else "  N/A"
        
        print(f"  {year} | {margin_str} | {roe_str} | {roa_str}")

# 5. Shareholder Returns
print("\n" + "="*70)
print("5. SHAREHOLDER RETURNS")
print("="*70)

for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    shareholder = analyzer.get_shareholder_metrics(period='annual')
    latest = shareholder[0]
    
    print(f"\n{ticker}:")
    
    # Handle None values
    div = latest['dividends_paid'][0]
    bb = latest['share_buybacks'][0]
    iss = latest['share_issuance'][0]
    net_ret = latest['net_shareholder_return'][0]
    payout = latest['payout_ratio'][0]
    
    print(f"  Dividends Paid: ${div:,.0f}" if div is not None else "  Dividends Paid: N/A")
    print(f"  Share Buybacks: ${bb:,.0f}" if bb is not None else "  Share Buybacks: N/A")
    print(f"  Share Issuance: ${iss:,.0f}" if iss is not None else "  Share Issuance: N/A")
    print(f"  Net Shareholder Return: ${net_ret:,.0f}" if net_ret is not None else "  Net Shareholder Return: N/A")
    
    if payout is not None:
        print(f"  Payout Ratio: {payout:.1%}")
    
    buybacks = bb or 0
    issuance = iss or 0
    
    if buybacks > 0 and issuance == 0:
        print(f"  ✓ Shareholder-friendly: Buying back shares")
    elif issuance > buybacks:
        print(f"  ⚠ Diluting shareholders")

# 6. Share Count Trends
print("\n" + "="*70)
print("6. SHARE COUNT TRENDS (Dilution Analysis)")
print("="*70)

for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    shares = analyzer.get_shares_outstanding(period='annual')
    
    if len(shares) >= 2:
        latest = shares['shares_outstanding'][0]
        oldest = shares['shares_outstanding'][-1]
        change = latest - oldest
        pct_change = (change / oldest) * 100
        
        print(f"\n{ticker}:")
        print(f"  Latest: {latest:,.0f} shares")
        print(f"  Oldest: {oldest:,.0f} shares")
        print(f"  Change: {change:,.0f} shares ({pct_change:+.1f}%)")
        
        if pct_change < 0:
            print(f"  ✓ Reducing share count (buybacks)")
        else:
            print(f"  ⚠ Increasing share count (dilution)")

# 7. Financial Health
print("\n" + "="*70)
print("7. FINANCIAL HEALTH")
print("="*70)

for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    metrics = analyzer.get_key_metrics(period='annual')
    latest = metrics[0]
    
    print(f"\n{ticker}:")
    
    # Handle None values
    total_debt = latest['total_debt'][0]
    cash = latest['cash'][0]
    net_debt = latest['net_debt'][0]
    debt_to_equity = latest['debt_to_equity'][0]
    
    print(f"  Total Debt: ${total_debt:,.0f}" if total_debt is not None else "  Total Debt: N/A")
    print(f"  Cash: ${cash:,.0f}" if cash is not None else "  Cash: N/A")
    print(f"  Net Debt: ${net_debt:,.0f}" if net_debt is not None else "  Net Debt: N/A")
    print(f"  Debt/Equity: {debt_to_equity:.2f}x" if debt_to_equity is not None else "  Debt/Equity: N/A")
    
    if debt_to_equity is not None:
        if debt_to_equity < 0.5:
            print(f"  ✓ Conservative leverage")
        elif debt_to_equity < 1.0:
            print(f"  ✓ Moderate leverage")
        elif debt_to_equity < 2.0:
            print(f"  ⚠ High leverage")
        else:
            print(f"  ⚠ Very high leverage")

# 8. Free Cash Flow
print("\n" + "="*70)
print("8. FREE CASH FLOW GENERATION")
print("="*70)

for ticker, analyzer in [("ADBE", adobe), ("ICFI", icf), ("BAH", bah)]:
    metrics = analyzer.get_key_metrics(period='annual')
    recent = metrics.head(3)
    
    print(f"\n{ticker}:")
    for i in range(len(recent)):
        period = recent['period_end_date'][i]
        fcf = recent['free_cash_flow'][i]
        revenue = recent['revenue'][i]
        
        year = period.split('-')[0] if isinstance(period, str) else str(period.year)
        
        if fcf is not None and revenue is not None:
            fcf_margin = (fcf / revenue) * 100
            print(f"  {year}: ${fcf:,.0f} ({fcf_margin:.1f}% of revenue)")

# 9. Summary Scorecard
print("\n" + "="*70)
print("9. SUMMARY SCORECARD")
print("="*70)

metrics_to_score = {
    'net_profit_margin': ('higher', 'Net Profit Margin'),
    'roe': ('higher', 'ROE'),
    'roa': ('higher', 'ROA'),
    'debt_to_equity': ('lower', 'Debt/Equity'),
    'free_cash_flow': ('higher', 'Free Cash Flow')
}

scores = {ticker: 0 for ticker in comparison['ticker']}

print("\nCategory                | Winner")
print("------------------------|------------------")

for metric, (direction, name) in metrics_to_score.items():
    if metric in comparison.columns:
        # Check if all values are None
        if comparison[metric].is_null().all():
            print(f"{name:<23} | N/A (no data)")
            continue
        
        if direction == 'higher':
            winner_idx = comparison[metric].arg_max()
        else:
            winner_idx = comparison[metric].arg_min()
        
        # Check if winner_idx is None
        if winner_idx is None:
            print(f"{name:<23} | N/A (no data)")
            continue
        
        winner = comparison['ticker'][winner_idx]
        scores[winner] += 1
        print(f"{name:<23} | {winner}")

print("\n--- OVERALL SCORES ---")
for ticker, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
    print(f"{ticker}: {score} points")

print("\n" + "="*70)
print("ANALYSIS COMPLETE")
print("="*70)
print("\nNote: Data has been cached. Run again for instant results!")
print("Tip: Export comparison to CSV with: comparison.write_csv('results.csv')")
