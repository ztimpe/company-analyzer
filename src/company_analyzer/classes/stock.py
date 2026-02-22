# This is a class that will initialize with a company ticker symbol and provide instantly some good information for the investor to use in determining the potentila for the company to beat the market.

from edgar import *
import polars as pl

# Configure Polars display settings
pl.Config.set_tbl_formatting("ASCII_FULL")
pl.Config.set_float_precision(0)


class Stock():
  """Obtain information on a publicly traded company that is helpful in assessing the potential as an investment."""

  def __init__(self, ticker: str, periods: int | None = 10):
    self.ticker = ticker
    self.company = Company(ticker)
    self.periods = periods
    self._retained_earnings_df = None  # Cache for retained earnings data


  def retained_earnings(self, periods: int | None = None, refresh: bool = False) -> pl.DataFrame:
    """Return the retained earnings for a given company along with the the associated years as a polars DataFrame.
    
    Args:
        periods: Number of periods to retrieve (uses instance periods if None)
        refresh: Force refresh the cached data
    """
    # Return cached data if available and not refreshing
    if self._retained_earnings_df is not None and not refresh:
      return self._retained_earnings_df
    
    company = self.company
    periods = periods if periods else self.periods

    if company is not None:
      cash_flow = (
        company
          .balance_sheet(periods = periods if periods else 30)
          .to_dataframe().loc["RetainedEarningsAccumulatedDeficit"]
          .to_frame()
      )
      retained_earnings = pl.DataFrame(cash_flow.reset_index().to_dict(orient='list'), strict=False)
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
      # Cache the result
      self._retained_earnings_df = retained_earnings
      return retained_earnings
    else:
      print(f"No retained earnings for {self.ticker} found for the given periods.")

  def cagr_calculator(self, beginning=None, ending=None, years=None, df=None, 
                   value_col="retained_earnings", year_col="year", as_string=True):
    """Calculate CAGR from either provided values or a dataframe
    
    Args:
        beginning: Starting value (optional if using cached data)
        ending: Ending value (optional if using cached data)
        years: Number of years (optional if using cached data)
        df: Polars DataFrame (uses cached retained_earnings if None)
        value_col: Column name containing values to calculate CAGR on
        year_col: Column name to sort by (usually year/date column)
        as_string: Return formatted percentage string if True, else decimal
    """
    # Use cached retained earnings if no df provided
    if df is None and beginning is None:
        df = self.retained_earnings()
    
    if df is not None:
        # Calculate from dataframe
        df_sorted = df.sort(year_col)
        beginning = df_sorted[value_col][0]
        ending = df_sorted[value_col][-1]
        years = len(df_sorted) - 1
    
    # Validate that we have all required values
    if beginning is None or ending is None or years is None:
        raise ValueError("Must provide either df or all of (beginning, ending, years)")
    
    # Robust CAGR calculation handling negative values
    # Case 1: Both positive - standard CAGR
    if beginning > 0 and ending > 0:
        cagr = (ending / beginning) ** (1 / years) - 1
    
    # Case 2: Both negative - inverse logic (becoming less negative is improvement)
    elif beginning < 0 and ending < 0:
        # Becoming less negative is improvement
        cagr = (abs(beginning) / abs(ending)) ** (1 / years) - 1
    
    # Case 3: Crossing zero - use absolute annual change rate
    else:
        # Calculate average annual absolute change as percentage of starting base
        total_change = ending - beginning
        cagr = total_change / (abs(beginning) * years)
    
    return f"{cagr * 100:.2f}%" if as_string else cagr

    
