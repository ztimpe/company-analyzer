# Test out the edgartools library
#%%
from dotenv import load_dotenv
load_dotenv()

from edgar import *
import polars as pl
# %%
pl.Config.set_tbl_formatting("ASCII_FULL")
pl.Config.set_float_precision(0)
# %%
ticker = "ICFI"
company = Company(ticker)
cash_flow = company.balance_sheet(periods = 30).to_dataframe().loc["RetainedEarningsAccumulatedDeficit"].to_frame()
retained_earnings = pl.DataFrame(cash_flow.reset_index().to_dict(orient='list'), strict=False)
#%%
retained_earnings = (
  retained_earnings
    .filter(pl.col("index").str.starts_with("FY"))
    .rename({'RetainedEarningsAccumulatedDeficit': 'retained_earnings'})
    .with_columns(
        pl.col("retained_earnings")
          .str.replace_all(",", "")  # Remove commas
          .str.replace_all("\\(", "-")  # Convert (123) to -123
          .str.replace_all("\\)", "")
          .cast(pl.Float64)
          .alias("retained_earnings"),
        pl.col("index")
          .str.strip_prefix("FY")      # remove the leading "FY"
          .str.strip_chars()           # optional: trim whitespace
          .cast(pl.Float64)
          .alias("year")
    )
    .drop("index")
)
print(retained_earnings)
# %%
min_max = retained_earnings.select(pl.col("retained_earnings").min().alias("min"), pl.col("retained_earnings").max().alias("max"))
print(min_max)
# %%
# Assuming your dataframe is sorted by year
cagr = (
    (retained_earnings.select(pl.col("retained_earnings")).head(1).item() / 
     retained_earnings.select(pl.col("retained_earnings")).tail(1).item())
    ** (1 / (retained_earnings.height - 1)) - 1
)

print(f"CAGR: {cagr:.2%}")
# %%
