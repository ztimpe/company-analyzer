"""Explore cash flow statement for shareholder metrics."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

analyzer = CompanyAnalyzer("AAPL")
cash_flow = analyzer.get_cash_flow_statement(period='annual')

print("=== Looking for shareholder-related items ===\n")

# Look for dividends
print("1. DIVIDENDS:")
div_rows = cash_flow.filter(cash_flow['label'].str.contains('(?i)dividend'))
if len(div_rows) > 0:
    print(div_rows[['label', 'standard_concept', '2024-09-28']])
else:
    print("No dividend rows found")

# Look for buybacks/repurchases
print("\n2. SHARE BUYBACKS/REPURCHASES:")
buyback_rows = cash_flow.filter(cash_flow['label'].str.contains('(?i)repurchase|buyback'))
if len(buyback_rows) > 0:
    print(buyback_rows[['label', 'standard_concept', '2024-09-28']])
else:
    print("No buyback rows found")

# Look for share issuance
print("\n3. SHARE ISSUANCE:")
issuance_rows = cash_flow.filter(cash_flow['label'].str.contains('(?i)issuance|proceeds.*stock'))
if len(issuance_rows) > 0:
    print(issuance_rows[['label', 'standard_concept', '2024-09-28']])
else:
    print("No issuance rows found")

# Show all labels for reference
print("\n\n=== All cash flow labels ===")
for i, label in enumerate(cash_flow['label']):
    print(f"{i}: {label}")
