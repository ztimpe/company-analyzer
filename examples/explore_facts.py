"""Explore company facts for shares outstanding history."""

from dotenv import load_dotenv
load_dotenv()

from edgar import Company

company = Company("AAPL")
facts = company.get_facts()

print("=== Facts Object Methods ===")
methods = [m for m in dir(facts) if not m.startswith('_')]
for method in methods:
    print(f"  - {method}")

print("\n\n=== Looking for shares outstanding in facts ===")

# Try to get shares outstanding concept
if hasattr(facts, 'get'):
    shares = facts.get('EntityCommonStockSharesOutstanding')
    if shares:
        print(f"\nEntityCommonStockSharesOutstanding found!")
        print(f"Type: {type(shares)}")
        print(shares)

# Try list_concepts
if hasattr(facts, 'list_concepts'):
    print("\n\n=== All Available Concepts ===")
    concepts = facts.list_concepts()
    print(f"Total concepts: {len(concepts)}")
    
    # Look for shares-related concepts
    print("\n=== Shares-related concepts ===")
    shares_concepts = [c for c in concepts if 'share' in c.lower() or 'stock' in c.lower()]
    for concept in shares_concepts[:20]:
        print(f"  - {concept}")

# Try to access as dictionary
print("\n\n=== Trying to access facts data ===")
if hasattr(facts, 'data'):
    print(f"Facts.data type: {type(facts.data)}")
    if isinstance(facts.data, dict):
        print(f"Keys: {list(facts.data.keys())[:10]}")
