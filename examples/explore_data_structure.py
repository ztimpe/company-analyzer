"""Explore the structure of financial data to understand available fields."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Create analyzer
analyzer = CompanyAnalyzer("AAPL")

# Get financial statements
print("=== INCOME STATEMENT ===")
income = analyzer.get_income_statement(period='annual')
print(f"Shape: {income.shape}")
print(f"\nColumns: {income.columns}")
print(f"\nFirst few rows:")
print(income.head(5))

print("\n\n=== BALANCE SHEET ===")
balance = analyzer.get_balance_sheet(period='annual')
print(f"Shape: {balance.shape}")
print(f"\nColumns: {balance.columns}")
print(f"\nFirst few rows:")
print(balance.head(5))

print("\n\n=== CASH FLOW STATEMENT ===")
cash_flow = analyzer.get_cash_flow_statement(period='annual')
print(f"Shape: {cash_flow.shape}")
print(f"\nColumns: {cash_flow.columns}")
print(f"\nFirst few rows:")
print(cash_flow.head(5))

# Look for specific fields we need
print("\n\n=== LOOKING FOR KEY FIELDS ===")

# Check income statement for net income and revenue
print("\nIncome statement 'label' column (line items):")
print(income['label'].unique()[:20])

print("\n\nBalance sheet 'label' column (line items):")
print(balance['label'].unique()[:20])

print("\n\nCash flow 'label' column (line items):")
print(cash_flow['label'].unique()[:20])
