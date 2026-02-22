"""Explore stock splits data."""

from dotenv import load_dotenv
load_dotenv()

from edgar import Company

company = Company("AAPL")

print("=== Looking for stock splits ===")

# Check company attributes
if hasattr(company, 'stock_splits'):
    print(f"stock_splits: {company.stock_splits}")

if hasattr(company, 'get_stock_splits'):
    print(f"get_stock_splits: {company.get_stock_splits()}")

# Check filings for 8-K (which announce splits)
print("\n=== Checking filings ===")
filings = company.get_filings(form='8-K')
print(f"Found {len(filings)} 8-K filings")

# Stock splits are typically announced in 8-K filings
# But for now, let's see if we can find split info in facts

facts = company.get_facts()

# Try to find split-related concepts
print("\n=== Looking for split concepts ===")
concepts = facts.list_supported_concepts()
split_concepts = [c for c in concepts if 'split' in c.lower() or 'adjustment' in c.lower()]
print(f"Split-related concepts: {split_concepts}")

# For now, note that stock splits might need to be manually tracked
# or extracted from 8-K filings, which is more complex
print("\n=== Note ===")
print("Stock splits are typically announced in 8-K filings.")
print("The edgar package doesn't have a direct 'get_stock_splits()' method.")
print("We may need to implement this differently or skip it for the MVP.")
