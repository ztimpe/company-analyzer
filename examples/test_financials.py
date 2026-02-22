"""Test script for financial statements - demonstrates getting real financial data."""

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Create an analyzer for Apple
print("Creating analyzer for AAPL...")
analyzer = CompanyAnalyzer("AAPL")

# Get income statement
print("\n--- Income Statement (Annual) ---")
print("Fetching from SEC... (this may take a moment)")
income = analyzer.get_income_statement(period='annual')
print(f"Shape: {income.shape[0]} periods x {income.shape[1]} columns")
print(f"Columns: {income.columns[:5]}...")  # Show first 5 columns
print("\nFirst few rows:")
print(income.head(3))

# Get balance sheet
print("\n--- Balance Sheet (Annual) ---")
balance = analyzer.get_balance_sheet(period='annual')
print(f"Shape: {balance.shape[0]} periods x {balance.shape[1]} columns")
print(f"Columns: {balance.columns[:5]}...")
print("\nFirst few rows:")
print(balance.head(3))

# Get cash flow statement
print("\n--- Cash Flow Statement (Annual) ---")
cash_flow = analyzer.get_cash_flow_statement(period='annual')
print(f"Shape: {cash_flow.shape[0]} periods x {cash_flow.shape[1]} columns")
print(f"Columns: {cash_flow.columns[:5]}...")
print("\nFirst few rows:")
print(cash_flow.head(3))

print("\n✓ Financial statements retrieved successfully!")
print("\nThe data has been cached. Run this script again to see how fast it is!")
print("\nTip: Try changing period='annual' to period='quarterly' for more detailed data")
