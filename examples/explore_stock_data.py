"""Explore what stock data is available from edgar package."""

from dotenv import load_dotenv
load_dotenv()

from edgar import Company

# Get Apple company
company = Company("ICFI")

print("=== Company Object Attributes ===")
print(dir(company))

print("\n\n=== Looking for stock-related data ===")

# Check for shares outstanding
if hasattr(company, 'shares_outstanding'):
    print(f"\nShares Outstanding: {company.shares_outstanding}")

if hasattr(company, 'common_shares_outstanding'):
    print(f"\nCommon Shares Outstanding: {company.common_shares_outstanding}")

# Check for facts
if hasattr(company, 'facts'):
    print("\n=== Company Facts ===")
    facts = company.facts
    print(f"Facts type: {type(facts)}")
    print(f"Facts: {facts}")

# Check for company facts
if hasattr(company, 'get_facts'):
    print("\n=== Get Facts Method ===")
    facts = company.get_facts()
    print(f"Facts type: {type(facts)}")
    
# Check what methods are available
print("\n\n=== Available Methods ===")
methods = [m for m in dir(company) if not m.startswith('_') and callable(getattr(company, m))]
for method in methods:
    print(f"  - {method}")
