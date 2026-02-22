"""Quick test script for company_analyzer package."""

from company_analyzer import CompanyAnalyzer

# Test basic import and initialization
print("Testing CompanyAnalyzer import...")
analyzer = CompanyAnalyzer("AAPL")
print(f"✓ Created analyzer for ticker: {analyzer.ticker}")

print("\nPackage is working! Ready for implementation.")
