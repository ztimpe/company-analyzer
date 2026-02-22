"""
Example: Analyzing historical trends with multiple years of data

This example shows how to use the years parameter to fetch more historical data
and analyze long-term trends.
"""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Fetch 10 years of historical data
print("Fetching 10 years of data for Apple...")
analyzer = CompanyAnalyzer("AAPL", years=10)

# Get key metrics
metrics = analyzer.get_key_metrics(period='annual')

print(f"\n{'='*70}")
print(f"APPLE - 10 YEAR FINANCIAL HISTORY")
print(f"{'='*70}")

print(f"\nPeriods available: {len(metrics)}")

# Show revenue trend
print("\n--- Revenue Trend ---")
for i in range(len(metrics)):
    period = metrics['period_end_date'][i]
    revenue = metrics['revenue'][i]
    if revenue:
        # Calculate year-over-year growth
        if i < len(metrics) - 1:
            prev_revenue = metrics['revenue'][i+1]
            if prev_revenue:
                growth = ((revenue - prev_revenue) / prev_revenue) * 100
                print(f"{period}: ${revenue/1e9:>6.1f}B  ({growth:+.1f}% YoY)")
            else:
                print(f"{period}: ${revenue/1e9:>6.1f}B")
        else:
            print(f"{period}: ${revenue/1e9:>6.1f}B")

# Show profitability trend
print("\n--- Profitability Trend ---")
print(f"{'Year':<12} {'Net Margin':>12} {'ROE':>8} {'ROA':>8}")
print("-" * 45)
for i in range(len(metrics)):
    period = metrics['period_end_date'][i]
    year = period.split('-')[0] if isinstance(period, str) else str(period.year)
    margin = metrics['net_profit_margin'][i]
    roe = metrics['roe'][i]
    roa = metrics['roa'][i]
    
    margin_str = f"{margin:>11.1%}" if margin is not None else "         N/A"
    roe_str = f"{roe:>7.1%}" if roe is not None else "     N/A"
    roa_str = f"{roa:>7.1%}" if roa is not None else "     N/A"
    
    print(f"{year:<12} {margin_str} {roe_str} {roa_str}")

# Show free cash flow trend
print("\n--- Free Cash Flow Trend ---")
for i in range(len(metrics)):
    period = metrics['period_end_date'][i]
    fcf = metrics['free_cash_flow'][i]
    revenue = metrics['revenue'][i]
    
    if fcf and revenue:
        fcf_margin = (fcf / revenue) * 100
        print(f"{period}: ${fcf/1e9:>6.1f}B  ({fcf_margin:.1f}% of revenue)")

# Calculate compound annual growth rate (CAGR)
if len(metrics) >= 2:
    latest_revenue = metrics['revenue'][0]
    oldest_revenue = metrics['revenue'][-1]
    years_span = len(metrics) - 1
    
    if latest_revenue and oldest_revenue and years_span > 0:
        cagr = ((latest_revenue / oldest_revenue) ** (1 / years_span) - 1) * 100
        print(f"\n--- Summary ---")
        print(f"Revenue CAGR ({years_span} years): {cagr:.1f}%")
        print(f"Total growth: {((latest_revenue - oldest_revenue) / oldest_revenue) * 100:.1f}%")

print(f"\n{'='*70}")
print("Note: First run fetches from SEC (slow). Subsequent runs use cache (fast)!")
print(f"{'='*70}")
