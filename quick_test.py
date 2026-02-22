"""Quick test to verify the library works."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Create analyzer for a company
print("Testing Company Analyzer Library")
print("=" * 50)

ticker = input("\nEnter a stock ticker (e.g., AAPL, MSFT, GOOGL): ").upper()

try:
    print(f"\nAnalyzing {ticker}...")
    analyzer = CompanyAnalyzer(ticker)
    
    # Get company info
    info = analyzer.company_info
    print(f"\n✓ Company: {info['name']}")
    print(f"  Sector: {info['sector']}")
    print(f"  Industry: {info['industry']}")
    
    # Get key metrics
    print(f"\n✓ Fetching key metrics...")
    metrics = analyzer.get_key_metrics()
    latest = metrics[0]
    
    print(f"\n  Financial Health:")
    print(f"  - Revenue: ${latest['revenue'][0]:,.0f}")
    print(f"  - Net Income: ${latest['net_income'][0]:,.0f}")
    print(f"  - Free Cash Flow: ${latest['free_cash_flow'][0]:,.0f}")
    
    print(f"\n  Profitability:")
    print(f"  - Net Profit Margin: {latest['net_profit_margin'][0]:.2%}")
    print(f"  - ROE: {latest['roe'][0]:.2%}")
    print(f"  - ROA: {latest['roa'][0]:.2%}")
    
    print(f"\n  Leverage:")
    print(f"  - Debt/Equity: {latest['debt_to_equity'][0]:.2f}x")
    print(f"  - Net Debt: ${latest['net_debt'][0]:,.0f}")
    
    # Get shareholder metrics
    print(f"\n✓ Fetching shareholder metrics...")
    shareholder = analyzer.get_shareholder_metrics()
    latest_sh = shareholder[0]
    
    print(f"\n  Shareholder Returns:")
    print(f"  - Dividends: ${latest_sh['dividends_paid'][0]:,.0f}")
    print(f"  - Buybacks: ${latest_sh['share_buybacks'][0]:,.0f}")
    print(f"  - Net Return: ${latest_sh['net_shareholder_return'][0]:,.0f}")
    
    print(f"\n✓ Success! The library is working perfectly.")
    print(f"\nData has been cached. Run again to see how fast it is!")
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    print(f"\nMake sure:")
    print(f"  1. You have EDGAR_IDENTITY set in .env")
    print(f"  2. The ticker symbol is valid")
    print(f"  3. You have internet connection")
