"""Debug annual filter."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

analyzer = CompanyAnalyzer("AAPL")
shares = analyzer.get_shares_outstanding(period='quarterly')

print("=== All fiscal_period values ===")
print(shares['fiscal_period'].unique())

print("\n=== Rows where fiscal_period == 'FY' ===")
fy_rows = shares.filter(shares['fiscal_period'] == 'FY')
print(f"Found {len(fy_rows)} FY rows")
print(fy_rows)
