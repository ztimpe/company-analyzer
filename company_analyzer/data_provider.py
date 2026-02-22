"""Data provider for retrieving company data from SEC EDGAR."""

# Import statements - bringing in code we need from other libraries
import os  # For accessing environment variables (like EDGAR_IDENTITY)
import polars as pl  # For working with data tables (DataFrames)
from typing import Optional  # For saying "this could be None"
from edgar import Company, set_identity  # The main classes from edgar package
from company_analyzer.exceptions import (  # Our custom error types
    CompanyNotFoundError,
    DataProviderError,
    InvalidTickerError,
)


class DataProvider:
    """
    Wrapper around edgartools for data retrieval and normalization.
    
    Think of this class as a translator that:
    - Talks to the SEC's EDGAR database (using edgartools)
    - Gets company financial data
    - Converts it to a format we can easily work with (Polars DataFrames)
    
    The SEC (Securities and Exchange Commission) requires you to identify yourself
    when accessing their data, so we handle that here.
    """
    
    def __init__(self, ticker: str, identity: str = None):
        """
        Initialize the data provider with a company ticker and SEC identity.
        
        Args:
            ticker: Stock symbol (e.g., 'AAPL' for Apple)
            identity: Your identity string for SEC (e.g., "John Doe john@example.com")
                     If None, we'll look for the EDGAR_IDENTITY environment variable
                     
        Raises:
            ValueError: If no identity is provided and EDGAR_IDENTITY env var is not set
            InvalidTickerError: If the ticker format is invalid
        """
        # Store the ticker (stock symbol)
        self.ticker = ticker.upper()  # .upper() converts to uppercase (AAPL not aapl)
        
        # Figure out what identity to use
        # If identity parameter is provided, use it
        # Otherwise, try to get it from environment variable
        # os.getenv('EDGAR_IDENTITY') looks for an environment variable named EDGAR_IDENTITY
        self.identity = identity or os.getenv('EDGAR_IDENTITY')
        
        # Check if we have an identity - if not, raise an error
        if not self.identity:
            # Raise means "stop and throw an error"
            raise ValueError(
                "SEC identity is required. Either:\n"
                "1. Pass identity parameter: DataProvider('AAPL', identity='Name email@example.com')\n"
                "2. Set EDGAR_IDENTITY environment variable: export EDGAR_IDENTITY='Name email@example.com'"
            )
        
        # Set the identity for edgar package to use
        # This tells the SEC who is accessing their data
        set_identity(self.identity)
        
        # We'll store the Company object here once we fetch it
        # Starting as None means "we haven't fetched it yet"
        self._company: Optional[Company] = None
    
    def get_company(self) -> Company:
        """
        Get the edgartools Company object for this ticker.
        
        This fetches company information from the SEC's EDGAR database.
        We cache it (store it) so we don't have to fetch it multiple times.
        
        Returns:
            Company object from edgartools with all company data
            
        Raises:
            CompanyNotFoundError: If the ticker doesn't exist
            DataProviderError: If there's a problem accessing EDGAR
        """
        # If we already fetched the company, just return it (caching)
        if self._company is not None:
            return self._company
        
        # Try to fetch the company from EDGAR
        try:
            # Company(ticker) creates a Company object by fetching data from SEC
            self._company = Company(self.ticker)
            # Return the company object
            return self._company
            
        except Exception as e:
            # If something went wrong, figure out what kind of error to raise
            # str(e) converts the error to a string so we can check what it says
            error_msg = str(e).lower()  # .lower() converts to lowercase for easier checking
            
            # Check if it's a "company not found" error
            if 'not found' in error_msg or 'no company' in error_msg:
                # Raise our custom CompanyNotFoundError
                raise CompanyNotFoundError(
                    f"Company with ticker '{self.ticker}' not found in EDGAR database"
                )
            else:
                # For any other error, raise a DataProviderError
                raise DataProviderError(
                    f"Error accessing EDGAR data for {self.ticker}: {e}"
                )

    
    def get_company_info(self) -> dict:
        """
        Extract basic company information.
        
        This gets the company's profile: name, what industry they're in, etc.
        Think of it like getting a company's business card.
        
        Returns:
            Dictionary with keys: name, sector, industry, description, ipo_year
            Example: {
                'name': 'Apple Inc.',
                'sector': 'Technology',
                'industry': 'Consumer Electronics',
                'description': 'Technology company...',
                'ipo_year': 1980
            }
        """
        # Get the Company object (this will fetch from EDGAR if we haven't already)
        company = self.get_company()
        
        # Extract the information we want from the Company object
        # We use getattr() which means "get this attribute, or None if it doesn't exist"
        # This is safer than company.name because it won't crash if name doesn't exist
        
        # Try to get IPO year from earliest filing date
        ipo_year = None
        try:
            # Get all filings and find the oldest one
            # This gives us an approximation of when the company went public
            # (companies start filing with SEC when they go public)
            filings = company.get_filings()
            if len(filings) > 0:
                # Get the oldest filing
                oldest_filing = filings[-1]
                # Extract the year from the filing date
                ipo_year = oldest_filing.filing_date.year if hasattr(oldest_filing.filing_date, 'year') else None
        except:
            # If we can't get filings, just leave it as None
            pass
        
        info = {
            'name': getattr(company, 'name', None),
            'sector': getattr(company, 'sector', None),
            'industry': getattr(company, 'industry', None),
            'description': getattr(company, 'description', None),
            'ipo_year': ipo_year
        }
        
        # Return the dictionary
        return info

    
    def get_financials(self, statement_type: str, period: str = 'annual', years: int = 3) -> pl.DataFrame:
        """
        Retrieve and normalize financial statement data.
        
        This gets financial statements (income statement, balance sheet, or cash flow)
        from the SEC and converts them to a nice table format.
        
        Args:
            statement_type: Which statement to get:
                          - 'income' = Income Statement (revenue, expenses, profit)
                          - 'balance' = Balance Sheet (assets, liabilities, equity)
                          - 'cash_flow' = Cash Flow Statement (cash in/out)
            period: 'annual' for yearly data, or 'quarterly' for every 3 months
            years: Number of years of historical data to fetch (default: 3)
                   - 3 = last 3 years (fast, from latest filing only)
                   - 10 = last 10 years (slower, fetches multiple filings)
                   - 20 = last 20 years (slowest, fetches many filings)
            
        Returns:
            Polars DataFrame with the financial data organized by time period
            
        Raises:
            DataProviderError: If we can't get the data or it's in an unexpected format
        """
        # Get the Company object
        company = self.get_company()
        
        try:
            # If requesting 3 years or less, use the fast path (latest filing only)
            if years <= 3:
                # Get the Financials object first
                # This contains all the financial statements
                if period == 'annual':
                    financials = company.get_financials()
                else:  # quarterly
                    financials = company.get_quarterly_financials()
                
                # Now get the specific statement we want
                if statement_type == 'income':
                    statement = financials.income_statement()
                elif statement_type == 'balance':
                    statement = financials.balance_sheet()
                elif statement_type == 'cash_flow':
                    statement = financials.cashflow_statement()
                else:
                    raise ValueError(
                        f"Invalid statement_type: {statement_type}. "
                        f"Must be 'income', 'balance', or 'cash_flow'"
                    )
                
                # Convert to DataFrame
                pandas_df = self._statement_to_pandas(statement)
                df = pl.from_pandas(pandas_df)
                
            else:
                # For more than 3 years, fetch from multiple 10-K filings
                # This is slower but gets more historical data
                df = self._get_multi_year_financials(statement_type, period, years)
            
            # Normalize the data (clean it up and make it consistent)
            normalized_df = self.normalize_financial_data(df, statement_type, period)
            
            # Return the normalized DataFrame
            return normalized_df
            
        except Exception as e:
            # If something went wrong, raise a DataProviderError
            raise DataProviderError(
                f"Error retrieving {statement_type} statement for {self.ticker}: {e}"
            )
    
    def _statement_to_pandas(self, statement):
        """
        Convert a statement object to a pandas DataFrame with data cleaning.
        
        Args:
            statement: Statement object from edgar package
            
        Returns:
            Cleaned pandas DataFrame
        """
        import pandas as pd
        
        # Convert the statement to a pandas DataFrame
        if hasattr(statement, 'to_dataframe'):
            pandas_df = statement.to_dataframe()
        elif hasattr(statement, 'df'):
            pandas_df = statement.df
        else:
            raise ValueError("Statement object doesn't have to_dataframe() or df attribute")
        
        # Clean the pandas DataFrame
        # Replace empty strings and non-numeric values with None
        pandas_df = pandas_df.replace('', None)
        
        # Convert numeric columns
        for col in pandas_df.columns:
            # Skip metadata columns that should be strings
            if col in ['concept', 'label', 'standard_concept', 'dimension', 
                      'dimension_axis', 'dimension_member', 'dimension_member_label',
                      'dimension_label', 'parent_concept', 'parent_abstract_concept']:
                continue
            
            # For other columns, try to convert to numeric, replacing errors with None
            if pandas_df[col].dtype == 'object':
                pandas_df[col] = pd.to_numeric(pandas_df[col], errors='coerce')
        
        return pandas_df
    
    def _get_multi_year_financials(self, statement_type: str, period: str, years: int) -> pl.DataFrame:
        """
        Fetch financial data from multiple 10-K filings to get more historical years.
        
        Each 10-K filing contains 3 years of comparative data. To get more years,
        we fetch older filings and combine their data.
        
        Args:
            statement_type: 'income', 'balance', or 'cash_flow'
            period: 'annual' or 'quarterly'
            years: Number of years to fetch
            
        Returns:
            Polars DataFrame with combined data from multiple filings
        """
        import pandas as pd
        
        company = self.get_company()
        
        # Get filings
        if period == 'annual':
            filings = company.get_filings(form="10-K")
        else:
            filings = company.get_filings(form="10-Q")
        
        # Map statement types to role patterns
        role_patterns = {
            'income': ['OPERATIONS', 'INCOME'],
            'balance': ['BALANCE'],
            'cash_flow': ['CASHFLOWS', 'CASH FLOWS']
        }
        
        all_periods_data = {}  # period_date -> DataFrame with that column
        base_df = None  # Will store the metadata columns
        
        # Fetch from multiple filings until we have enough years
        filings_needed = min((years // 2) + 2, len(filings))  # Each filing has ~3 years
        
        for i in range(filings_needed):
            try:
                filing = filings[i]
                xbrl = filing.xbrl()
                
                if not xbrl or not xbrl.statements:
                    continue
                
                # Find the right statement
                statement = None
                for stmt in xbrl.statements:
                    role = stmt.role_or_type.upper()
                    if any(pattern in role for pattern in role_patterns[statement_type]):
                        statement = stmt
                        break
                
                if not statement:
                    continue
                
                # Convert to pandas
                pandas_df = self._statement_to_pandas(statement)
                
                # Get year columns
                year_cols = [col for col in pandas_df.columns 
                           if '-' in str(col) and len(str(col)) == 10]
                
                # Store base metadata if we haven't yet
                if base_df is None:
                    metadata_cols = [col for col in ['concept', 'label', 'standard_concept'] 
                                   if col in pandas_df.columns]
                    base_df = pandas_df[metadata_cols].copy()
                
                # Add new periods that we haven't seen yet
                for year_col in year_cols:
                    if year_col not in all_periods_data:
                        all_periods_data[year_col] = pandas_df[year_col]
                
                # Stop if we have enough
                if len(all_periods_data) >= years:
                    break
                    
            except Exception as e:
                # Skip filings that fail
                continue
        
        if not all_periods_data or base_df is None:
            raise DataProviderError(f"Could not fetch any data for {self.ticker}")
        
        # Combine all periods into one DataFrame
        result = base_df.copy()
        
        # Add period columns in reverse chronological order (newest first)
        for period_date in sorted(all_periods_data.keys(), reverse=True):
            result[period_date] = all_periods_data[period_date]
        
        # Convert to polars
        return pl.from_pandas(result)
        """
        Retrieve and normalize financial statement data.
        
        This gets financial statements (income statement, balance sheet, or cash flow)
        from the SEC and converts them to a nice table format.
        
        Args:
            statement_type: Which statement to get:
                          - 'income' = Income Statement (revenue, expenses, profit)
                          - 'balance' = Balance Sheet (assets, liabilities, equity)
                          - 'cash_flow' = Cash Flow Statement (cash in/out)
            period: 'annual' for yearly data, or 'quarterly' for every 3 months
            
        Returns:
            Polars DataFrame with the financial data organized by time period
            
        Raises:
            DataProviderError: If we can't get the data or it's in an unexpected format
        """
        # Get the Company object
        company = self.get_company()
        
        try:
            # Get the Financials object first
            # This contains all the financial statements
            if period == 'annual':
                financials = company.get_financials()
            else:  # quarterly
                financials = company.get_quarterly_financials()
            
            # Now get the specific statement we want
            if statement_type == 'income':
                # Get income statement from the Financials object
                # income_statement is a method, so we need to call it
                statement = financials.income_statement()
            elif statement_type == 'balance':
                # Get balance sheet
                statement = financials.balance_sheet()
            elif statement_type == 'cash_flow':
                # Get cash flow statement
                statement = financials.cashflow_statement()
            else:
                # If statement_type is something else, raise an error
                raise ValueError(
                    f"Invalid statement_type: {statement_type}. "
                    f"Must be 'income', 'balance', or 'cash_flow'"
                )
            
            # Convert the statement to a Polars DataFrame
            # The statement object should have a way to convert to pandas
            if hasattr(statement, 'to_dataframe'):
                # If it has a to_dataframe method, use it
                pandas_df = statement.to_dataframe()
                # Clean the pandas DataFrame before converting to polars
                # Replace empty strings and non-numeric values with None
                pandas_df = pandas_df.replace('', None)
                
                # Also replace any strings that look like URLs or other non-numeric data
                # in columns that should be numeric
                import pandas as pd
                import numpy as np
                for col in pandas_df.columns:
                    # Skip metadata columns that should be strings
                    if col in ['concept', 'label', 'standard_concept', 'dimension', 
                              'dimension_axis', 'dimension_member', 'dimension_member_label',
                              'dimension_label', 'parent_concept', 'parent_abstract_concept']:
                        continue
                    
                    # For other columns, try to convert to numeric, replacing errors with None
                    if pandas_df[col].dtype == 'object':
                        pandas_df[col] = pd.to_numeric(pandas_df[col], errors='coerce')
                
                # Convert to polars
                df = pl.from_pandas(pandas_df)
            elif hasattr(statement, 'df'):
                # If it has a df attribute, use that
                pandas_df = statement.df
                # Clean it the same way
                pandas_df = pandas_df.replace('', None)
                
                import pandas as pd
                import numpy as np
                for col in pandas_df.columns:
                    if col in ['concept', 'label', 'standard_concept', 'dimension', 
                              'dimension_axis', 'dimension_member', 'dimension_member_label',
                              'dimension_label', 'parent_concept', 'parent_abstract_concept']:
                        continue
                    if pandas_df[col].dtype == 'object':
                        pandas_df[col] = pd.to_numeric(pandas_df[col], errors='coerce')
                
                df = pl.from_pandas(pandas_df)
            else:
                # Try to convert directly
                df = pl.DataFrame(statement)
            
            # Normalize the data (clean it up and make it consistent)
            normalized_df = self.normalize_financial_data(df, statement_type, period)
            
            # Return the normalized DataFrame
            return normalized_df
            
        except Exception as e:
            # If something went wrong, raise a DataProviderError
            raise DataProviderError(
                f"Error retrieving {statement_type} statement for {self.ticker}: {e}"
            )

    
    def normalize_financial_data(self, df: pl.DataFrame, statement_type: str, 
                                 period: str) -> pl.DataFrame:
        """
        Convert edgartools data to a consistent, clean format.
        
        Financial data from the SEC can be messy - different column names, formats, etc.
        This function cleans it up and makes it consistent so it's easy to work with.
        
        Think of this like organizing a messy pile of receipts into a neat spreadsheet
        with consistent column names and formats.
        
        Args:
            df: The raw DataFrame from edgartools
            statement_type: Which type of statement ('income', 'balance', 'cash_flow')
            period: 'annual' or 'quarterly'
            
        Returns:
            Clean Polars DataFrame with consistent column names and structure
        """
        # The data from edgartools comes in a specific format where:
        # - Rows are financial line items (like "Revenue", "Net Income")
        # - Columns are time periods (like "FY2023", "FY2022")
        # We need to "pivot" this so each row is a time period
        
        # First, let's reset the index to make the row names a regular column
        # In pandas/polars, the "index" is like row labels
        # We want to make those labels into a regular column we can work with
        df = df.with_row_count("line_item")  # Add row numbers as a column
        
        # Get the column names (these are the time periods like "FY2023")
        period_columns = [col for col in df.columns if col != "line_item"]
        
        # Now we need to "melt" the DataFrame
        # Melting means: turn columns into rows
        # Before: | line_item | FY2023 | FY2022 |
        #         | Revenue   | 100    | 90     |
        # After:  | line_item | period | value |
        #         | Revenue   | FY2023 | 100   |
        #         | Revenue   | FY2022 | 90    |
        
        # For now, let's return a simplified version
        # We'll implement full normalization as we build out the features
        # This is a placeholder that returns the data in a usable format
        
        # TODO: Implement full normalization with proper column mapping
        # For now, just ensure we have the basic structure
        return df
