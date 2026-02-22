"""Explore shares outstanding data."""

from dotenv import load_dotenv
load_dotenv()

from edgar import Company

company = Company("AAPL")
facts = company.get_facts()

print("=== Shares Outstanding (current) ===")
shares = facts.shares_outstanding
print(f"Type: {type(shares)}")
print(f"Value: {shares}")

print("\n\n=== Shares Outstanding Fact ===")
shares_fact = facts.shares_outstanding_fact
print(f"Type: {type(shares_fact)}")
print(shares_fact)

print("\n\n=== Public Float ===")
pf = facts.public_float
print(f"Type: {type(pf)}")
print(f"Value: {pf}")

print("\n\n=== Public Float Fact ===")
pf_fact = facts.public_float_fact
print(f"Type: {type(pf_fact)}")
print(pf_fact)

# Try to get time series
print("\n\n=== Time Series for Shares Outstanding ===")
if hasattr(facts, 'time_series'):
    ts = facts.time_series('EntityCommonStockSharesOutstanding')
    print(f"Type: {type(ts)}")
    print(ts)

# Try to get concept
print("\n\n=== Get Concept ===")
if hasattr(facts, 'get_concept'):
    concept = facts.get_concept('EntityCommonStockSharesOutstanding')
    print(f"Type: {type(concept)}")
    if concept:
        print(concept)
        
        # Try to convert to dataframe
        if hasattr(concept, 'to_dataframe'):
            df = concept.to_dataframe()
            print(f"\nDataFrame shape: {df.shape}")
            print(df.head(10))
