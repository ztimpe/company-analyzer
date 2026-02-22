"""
Example: Getting company profile information including IPO year

This example shows how to access basic company information including
the approximate year the company went public.
"""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

# Analyze several companies
companies = ["AAPL", "TSLA", "GOOGL", "META"]

print("="*70)
print("COMPANY PROFILES")
print("="*70)

for ticker in companies:
    analyzer = CompanyAnalyzer(ticker)
    info = analyzer.company_info
    
    print(f"\n{ticker}: {info['name']}")
    print(f"  Industry: {info['industry']}")
    print(f"  Public Since (approx): {info['ipo_year']}")
    
    # Calculate how long they've been public
    if info['ipo_year']:
        years_public = 2026 - info['ipo_year']
        print(f"  Years Public: ~{years_public} years")

print("\n" + "="*70)
print("Note: IPO year is based on earliest SEC EDGAR filing.")
print("For companies that went public before 1994 (when EDGAR started),")
print("this will show 1994 instead of the actual IPO year.")
print("="*70)
