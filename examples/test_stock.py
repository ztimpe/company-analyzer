#%%
# # Test script for Stock class
from dotenv import load_dotenv
load_dotenv()

import polars as pl
from scripts.classes.stock import Stock
#%%
# Create a Stock instance
ticker = "ICFI"
stock = Stock(ticker=ticker, periods=10)

print(f"Testing Stock class with ticker: {stock.ticker}")
print(f"Company: {stock.company}")
#%%
# Test retained_earnings method
print("\n--- Testing retained_earnings ---")
retained = stock.retained_earnings(ticker=ticker, periods=10)
print(retained)
#%%
# Test CAGR calculator with dataframe
print("\n--- Testing cagr_calculator with dataframe ---")
cagr = stock.cagr_calculator(df=retained, year_col="year", value_col="retained_earnings")
print(f"CAGR: {cagr}")

# Test CAGR calculator with direct values
print("\n--- Testing cagr_calculator with values ---")
cagr_direct = stock.cagr_calculator(beginning=100, ending=200, years=5)
print(f"CAGR (direct): {cagr_direct}")

# %%
