"""Find specific fields we need for key metrics."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

analyzer = CompanyAnalyzer("AAPL")

# Get statements
income = analyzer.get_income_statement(period='annual')
balance = analyzer.get_balance_sheet(period='annual')
cash_flow = analyzer.get_cash_flow_statement(period='annual')

print("=== SEARCHING FOR KEY FIELDS ===\n")

# Look for Net Income
print("1. NET INCOME (from income statement):")
net_income_rows = income.filter(
    income['label'].str.contains('(?i)net income') | 
    income['standard_concept'].str.contains('(?i)netincome')
)
print(net_income_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Revenue
print("\n2. REVENUE (from income statement):")
revenue_rows = income.filter(
    income['label'].str.contains('(?i)net sales|revenue') | 
    income['standard_concept'].str.contains('(?i)revenue')
)
print(revenue_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Total Assets
print("\n3. TOTAL ASSETS (from balance sheet):")
assets_rows = balance.filter(
    balance['label'].str.contains('(?i)total assets')
)
print(assets_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Total Equity
print("\n4. TOTAL EQUITY (from balance sheet):")
equity_rows = balance.filter(
    balance['label'].str.contains('(?i)total.*equity|shareholders.*equity')
)
print(equity_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Total Debt
print("\n5. TOTAL DEBT (from balance sheet):")
debt_rows = balance.filter(
    balance['label'].str.contains('(?i)debt|borrowing')
)
print(debt_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Cash
print("\n6. CASH (from balance sheet):")
cash_rows = balance.filter(
    balance['label'].str.contains('(?i)^cash and cash')
)
print(cash_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Operating Cash Flow
print("\n7. OPERATING CASH FLOW (from cash flow):")
ocf_rows = cash_flow.filter(
    cash_flow['label'].str.contains('(?i)cash.*operating|operating.*cash') |
    cash_flow['standard_concept'].str.contains('(?i)NetCashProvidedByUsedInOperating')
)
print(ocf_rows[['label', 'standard_concept', '2024-09-28']])

# Look for Capital Expenditures
print("\n8. CAPITAL EXPENDITURES (from cash flow):")
capex_rows = cash_flow.filter(
    cash_flow['label'].str.contains('(?i)capital|property.*equipment') |
    cash_flow['standard_concept'].str.contains('(?i)PaymentsToAcquirePropertyPlantAndEquipment')
)
print(capex_rows[['label', 'standard_concept', '2024-09-28']])
