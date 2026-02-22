"""Debug operating cash flow extraction."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

analyzer = CompanyAnalyzer("AAPL")
cash_flow = analyzer.get_cash_flow_statement(period='annual')

print("=== All labels in cash flow statement ===")
for i, label in enumerate(cash_flow['label']):
    print(f"{i}: {label}")

print("\n\n=== Looking for operating cash flow ===")
# Try different search terms
search_terms = ['operating', 'cash.*operating', 'generated.*operating', 'provided.*operating']

for term in search_terms:
    print(f"\nSearching for: {term}")
    filtered = cash_flow.filter(cash_flow['label'].str.contains(f'(?i){term}'))
    if len(filtered) > 0:
        print(filtered[['label', 'standard_concept', '2024-09-28']])
