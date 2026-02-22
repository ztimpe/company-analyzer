"""Main CompanyAnalyzer class for analyzing publicly traded companies."""

# Import statements - bringing in the pieces we've built
from pathlib import Path  # For working with file paths
from typing import Optional  # For saying "this could be None"
import re  # For regular expressions (pattern matching in text)

# Import our custom modules
from company_analyzer.database import DatabaseManager  # Our database layer
from company_analyzer.data_provider import DataProvider  # Our SEC data fetcher
from company_analyzer.exceptions import InvalidTickerError  # Our custom errors


class CompanyAnalyzer:
    """
    Main analyzer class for company financial analysis.
    
    This is the main class users interact with. Think of it as a control center that:
    - Validates the stock ticker
    - Manages the database (for caching data)
    - Fetches data from SEC (using DataProvider)
    - Provides easy methods to get company info and financial data
    
    Example usage:
        analyzer = CompanyAnalyzer("AAPL")
        info = analyzer.company_info
        print(f"Company: {info['name']}")
    """
    
    def __init__(self, ticker: str, db_path: str = "~/.company-analyzer/companies.db",
                 use_cache: bool = True, identity: str = None, years: int = 3):
        """
        Initialize analyzer with a stock ticker.
        
        This sets up everything we need to analyze a company:
        - Validates the ticker format
        - Sets up the database connection
        - Creates a data provider to fetch from SEC
        - Fetches and caches basic company info
        
        Args:
            ticker: Stock symbol (e.g., 'AAPL' for Apple)
                   Must be 1-5 uppercase letters
            db_path: Where to store the database file
                    Default: ~/.company-analyzer/companies.db
                    ~ means your home directory (like /Users/yourname on Mac)
                    Tip: Use different paths for scripts vs notebooks to avoid locking issues
            use_cache: Whether to use cached data from database
                      True = check database first (faster, might be outdated)
                      False = always fetch fresh data from SEC (slower, always current)
            identity: Your SEC identity (e.g., "John Doe john@example.com")
                     If None, will look for EDGAR_IDENTITY environment variable
            years: Number of years of historical data to fetch (default: 3)
                   - 3 = last 3 years (fast, from latest filing only)
                   - 10 = last 10 years (slower, fetches multiple filings)
                   - 20 = last 20 years (slowest, fetches many filings)
                     
        Raises:
            InvalidTickerError: If ticker format is invalid (not 1-5 letters)
            ValueError: If SEC identity not provided
            CompanyNotFoundError: If ticker doesn't exist in SEC database
            RuntimeError: If database is locked by another process
        """
        # Validate the ticker format before doing anything else
        # This prevents wasting time if the ticker is obviously wrong
        self._validate_ticker(ticker)
        
        # Store the ticker in uppercase (AAPL not aapl)
        self.ticker = ticker.upper()
        
        # Store whether we should use caching
        self.use_cache = use_cache
        
        # Store how many years of history to fetch
        self.years = years
        
        # Initialize the database manager
        # This creates/opens the database file and sets up tables
        self.db = DatabaseManager(db_path)
        
        # Initialize the data provider
        # This sets up our connection to SEC EDGAR
        self.data_provider = DataProvider(self.ticker, identity=identity)
        
        # Fetch and cache basic company information
        # We do this during initialization so it's ready when needed
        self._fetch_and_cache_company_info()
    
    def _validate_ticker(self, ticker: str) -> None:
        """
        Validate that the ticker format is correct.
        
        Stock tickers must be 1-5 uppercase letters (like AAPL, MSFT, GOOGL).
        This checks the format before we try to fetch data.
        
        Think of this like checking if an email address has an @ symbol
        before trying to send an email.
        
        Args:
            ticker: The stock symbol to validate
            
        Raises:
            InvalidTickerError: If ticker format is invalid
        """
        # Check if ticker is None or empty string
        if not ticker:
            raise InvalidTickerError("Ticker cannot be empty")
        
        # Check if ticker is a string (not a number or other type)
        if not isinstance(ticker, str):
            raise InvalidTickerError(f"Ticker must be a string, got {type(ticker)}")
        
        # Use regular expression to check format
        # ^[A-Z]{1,5}$ means:
        # ^ = start of string
        # [A-Z] = any uppercase letter
        # {1,5} = between 1 and 5 times
        # $ = end of string
        # re.match checks if the pattern matches
        # We use ticker.upper() to check the uppercase version
        if not re.match(r'^[A-Z]{1,5}$', ticker.upper()):
            raise InvalidTickerError(
                f"Invalid ticker format: '{ticker}'. "
                f"Ticker must be 1-5 letters (e.g., 'AAPL', 'MSFT')"
            )
    
    def _fetch_and_cache_company_info(self) -> None:
        """
        Fetch company information and save it to the database.
        
        This gets basic company info (name, sector, etc.) and stores it
        in the database so we don't have to fetch it again later.
        
        Think of this like looking up a contact's info once and saving it
        to your phone's contacts.
        """
        # Check if we should use cached data
        if self.use_cache:
            # Try to get company info from database
            cached_info = self.db.get_company_info(self.ticker)
            # If we found it in the database, we're done!
            if cached_info is not None:
                return  # Exit the function early
        
        # If we get here, we need to fetch from SEC
        # Get company info from the data provider
        info = self.data_provider.get_company_info()
        
        # Save it to the database for next time
        self.db.save_company_info(self.ticker, info)
    
    @property
    def company_info(self) -> dict:
        """
        Get basic company information.
        
        This is a "property" which means you access it like an attribute:
            analyzer.company_info  (not analyzer.company_info())
        
        It returns a dictionary with the company's profile information.
        
        Returns:
            Dictionary with keys:
            - name: Company name (e.g., "Apple Inc.")
            - sector: Business sector (e.g., "Technology")
            - industry: Specific industry (e.g., "Consumer Electronics")
            - description: Text description of what the company does
            - ipo_year: Approximate year company went public (based on earliest SEC filing)
                       Note: This is the year of the earliest EDGAR filing, which may be
                       later than the actual IPO for older companies (EDGAR started in 1994)
            
        Example:
            info = analyzer.company_info
            print(f"{info['name']} is in the {info['sector']} sector")
            print(f"Public since approximately {info['ipo_year']}")
        """
        # Get company info from database
        # We know it's there because we fetched it in __init__
        info = self.db.get_company_info(self.ticker)
        
        # If for some reason it's not in the database, fetch it now
        if info is None:
            info = self.data_provider.get_company_info()
            self.db.save_company_info(self.ticker, info)
        
        # Return the info dictionary
        return info

    
    def get_income_statement(self, period: str = 'annual', 
                            start_date: str = None, 
                            end_date: str = None) -> 'pl.DataFrame':
        """
        Retrieve income statement data.
        
        The income statement shows a company's revenues, expenses, and profit over time.
        Think of it like a report card showing: "We made $X, spent $Y, and kept $Z as profit"
        
        Key metrics you'll find:
        - Revenue: Total money coming in from sales
        - Cost of Revenue: Direct costs to make/deliver products
        - Gross Profit: Revenue - Cost of Revenue
        - Operating Expenses: Running the business (salaries, rent, marketing)
        - Net Income: Final profit after all expenses
        
        Args:
            period: 'annual' for yearly data, 'quarterly' for every 3 months
                   Annual = full year results (FY2023, FY2022, etc.)
                   Quarterly = Q1, Q2, Q3, Q4 for each year
            start_date: Optional - only get data from this date forward (YYYY-MM-DD)
            end_date: Optional - only get data up to this date (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame with income statement data
            Each row is a time period, columns are financial line items
            
        Example:
            # Get annual income statements
            income = analyzer.get_income_statement(period='annual')
            
            # Get quarterly data for last 2 years
            income = analyzer.get_income_statement(
                period='quarterly',
                start_date='2022-01-01'
            )
        """
        # Import polars here to avoid circular imports
        import polars as pl
        from datetime import datetime
        
        # Convert date strings to date objects if provided
        # This allows filtering by date range
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None
        
        # Check if we should use cached data
        if self.use_cache:
            # Try to get from database first
            cached_data = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='income',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='financial_statements',
                period_type=period
            )
            
            # If we found cached data, return it
            if cached_data is not None and len(cached_data) > 0:
                return cached_data
        
        # If we get here, we need to fetch from SEC
        # Get the data from our data provider
        df = self.data_provider.get_financials('income', period, years=self.years)
        
        # Save to database for next time
        self.db.save_data(
            ticker=self.ticker,
            data_type='income',
            data=df,
            table='financial_statements',
            period_type=period
        )
        
        # Apply date filtering if requested
        if start_date_obj or end_date_obj:
            # Get the cached data with filtering applied
            df = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='income',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='financial_statements',
                period_type=period
            )
        
        # Return the DataFrame
        return df

    
    def get_balance_sheet(self, period: str = 'annual',
                         start_date: str = None,
                         end_date: str = None) -> 'pl.DataFrame':
        """
        Retrieve balance sheet data.
        
        The balance sheet is a snapshot of what a company owns and owes at a point in time.
        Think of it like a financial photograph showing the company's financial position.
        
        Key sections:
        - Assets: What the company owns (cash, buildings, inventory, etc.)
        - Liabilities: What the company owes (loans, bills to pay, etc.)
        - Equity: What's left for shareholders (Assets - Liabilities)
        
        The fundamental equation: Assets = Liabilities + Equity
        
        Args:
            period: 'annual' for yearly snapshots, 'quarterly' for every 3 months
            start_date: Optional - only get data from this date forward (YYYY-MM-DD)
            end_date: Optional - only get data up to this date (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame with balance sheet data
            Each row is a time period, columns are balance sheet items
            
        Example:
            # Get annual balance sheets
            balance = analyzer.get_balance_sheet(period='annual')
            
            # See how much cash the company has over time
            print(balance['cash_and_equivalents'])
        """
        # Import polars here
        import polars as pl
        from datetime import datetime
        
        # Convert date strings to date objects if provided
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None
        
        # Check cache first if enabled
        if self.use_cache:
            cached_data = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='balance',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='financial_statements',
                period_type=period
            )
            
            if cached_data is not None and len(cached_data) > 0:
                return cached_data
        
        # Fetch from SEC if not cached
        df = self.data_provider.get_financials('balance', period, years=self.years)
        
        # Save to database
        self.db.save_data(
            ticker=self.ticker,
            data_type='balance',
            data=df,
            table='financial_statements',
            period_type=period
        )
        
        # Apply date filtering if requested
        if start_date_obj or end_date_obj:
            df = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='balance',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='financial_statements',
                period_type=period
            )
        
        return df

    
    def get_cash_flow_statement(self, period: str = 'annual',
                               start_date: str = None,
                               end_date: str = None) -> 'pl.DataFrame':
        """
        Retrieve cash flow statement data.
        
        The cash flow statement shows how cash moves in and out of the company.
        Think of it like your bank statement - tracking actual cash, not just promises.
        
        Why it matters: A company can be "profitable" on paper but run out of cash!
        This statement shows the real cash situation.
        
        Key sections:
        - Operating Cash Flow: Cash from running the business
        - Investing Cash Flow: Cash spent on/from investments (buying equipment, etc.)
        - Financing Cash Flow: Cash from/to investors and lenders
          - Includes dividends paid to shareholders
          - Includes share buybacks (company buying its own stock)
          - Includes share issuance (company selling new shares - dilution!)
        
        Args:
            period: 'annual' for yearly data, 'quarterly' for every 3 months
            start_date: Optional - only get data from this date forward (YYYY-MM-DD)
            end_date: Optional - only get data up to this date (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame with cash flow data
            Each row is a time period, columns are cash flow items
            Includes share_issuance field (important for dilution analysis)
            
        Example:
            # Get annual cash flow statements
            cash_flow = analyzer.get_cash_flow_statement(period='annual')
            
            # Check if company is buying back shares (good for shareholders)
            print(cash_flow['share_buybacks'])
            
            # Check if company is issuing new shares (dilutes existing shareholders)
            print(cash_flow['share_issuance'])
        """
        # Import polars here
        import polars as pl
        from datetime import datetime
        
        # Convert date strings to date objects if provided
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None
        
        # Check cache first if enabled
        if self.use_cache:
            cached_data = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='cash_flow',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='financial_statements',
                period_type=period
            )
            
            if cached_data is not None and len(cached_data) > 0:
                return cached_data
        
        # Fetch from SEC if not cached
        df = self.data_provider.get_financials('cash_flow', period, years=self.years)
        
        # Save to database
        # Note: This includes share_issuance field which is important for
        # analyzing shareholder dilution
        self.db.save_data(
            ticker=self.ticker,
            data_type='cash_flow',
            data=df,
            table='financial_statements',
            period_type=period
        )
        
        # Apply date filtering if requested
        if start_date_obj or end_date_obj:
            df = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='cash_flow',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='financial_statements',
                period_type=period
            )
        
        return df

    def get_key_metrics(self, period: str = 'annual') -> 'pl.DataFrame':
        """
        Calculate and return key financial metrics.
        
        This method extracts important financial metrics from the three financial
        statements and calculates useful ratios. Think of it as a financial health
        scorecard that shows how well the company is performing.
        
        Metrics included:
        - Net Income: Bottom-line profit
        - Revenue: Total sales
        - Free Cash Flow: Cash left after capital expenditures (OCF - CapEx)
        - Total Debt: Short-term + Long-term debt
        - Net Debt: Total debt - Cash (how much debt after using cash to pay it off)
        - Net Profit Margin: (Net Income / Revenue) - what % of sales becomes profit
        - ROE (Return on Equity): (Net Income / Total Equity) - profit per dollar of equity
        - ROA (Return on Assets): (Net Income / Total Assets) - profit per dollar of assets
        - Debt to Equity Ratio: (Total Debt / Total Equity) - how leveraged the company is
        
        Args:
            period: 'annual' for yearly data, 'quarterly' for every 3 months
            
        Returns:
            Polars DataFrame with one row per time period and columns for each metric
            Each row represents a fiscal period with all calculated metrics
            
        Example:
            # Get annual key metrics
            metrics = analyzer.get_key_metrics(period='annual')
            
            # See the metrics for the most recent year
            print(metrics.head(1))
            
            # Check if the company is profitable
            print(f"Net Profit Margin: {metrics['net_profit_margin'][0]:.2%}")
        """
        # Import polars here
        import polars as pl
        
        # Get the three financial statements
        # We need all three to calculate the metrics
        income = self.get_income_statement(period=period)
        balance = self.get_balance_sheet(period=period)
        cash_flow = self.get_cash_flow_statement(period=period)
        
        # Helper function to extract a value from a statement
        # This finds a row matching the standard_concept and returns the value
        def extract_value(df: pl.DataFrame, standard_concept: str, label_contains: str = None):
            """
            Extract a single value from a financial statement.
            
            Args:
                df: The financial statement DataFrame
                standard_concept: The standard GAAP concept name to look for
                label_contains: Optional - also search in the label field
                
            Returns:
                A polars Series with values for each time period, or None if not found
            """
            # Try to find by standard_concept first
            if standard_concept:
                # Filter rows where standard_concept matches
                filtered = df.filter(pl.col('standard_concept') == standard_concept)
                if len(filtered) > 0:
                    # Get the first matching row
                    row = filtered[0]
                    # Get all the year columns (columns that look like dates)
                    # Year columns are like '2024-09-28', '2023-09-30', etc.
                    year_cols = [col for col in df.columns if col not in 
                                ['line_item', 'concept', 'label', 'standard_concept', 
                                 'level', 'abstract', 'dimension', 'is_breakdown',
                                 'dimension_axis', 'dimension_member', 'dimension_member_label',
                                 'dimension_label', 'balance', 'weight', 'preferred_sign',
                                 'parent_concept', 'parent_abstract_concept']]
                    # Return just the year columns as a dictionary
                    return {col: row[col][0] for col in year_cols}
            
            # If not found by standard_concept, try label
            if label_contains:
                filtered = df.filter(pl.col('label').str.contains(f'(?i){label_contains}'))
                if len(filtered) > 0:
                    row = filtered[0]
                    year_cols = [col for col in df.columns if col not in 
                                ['line_item', 'concept', 'label', 'standard_concept', 
                                 'level', 'abstract', 'dimension', 'is_breakdown',
                                 'dimension_axis', 'dimension_member', 'dimension_member_label',
                                 'dimension_label', 'balance', 'weight', 'preferred_sign',
                                 'parent_concept', 'parent_abstract_concept']]
                    return {col: row[col][0] for col in year_cols}
            
            # If still not found, return None
            return None
        
        # Extract the raw values we need from each statement
        # From income statement
        net_income = extract_value(income, 'NetIncome')
        revenue = extract_value(income, 'Revenue')
        
        # From balance sheet
        total_assets = extract_value(balance, 'Assets')
        total_equity = extract_value(balance, 'AllEquityBalance', 'Total shareholders')
        short_term_debt = extract_value(balance, 'ShortTermDebt', 'Term debt')
        long_term_debt = extract_value(balance, 'LongTermDebt')
        cash = extract_value(balance, 'CashAndMarketableSecurities', 'Cash and cash equivalents')
        
        # From cash flow statement
        # Operating cash flow doesn't have a standard_concept, so we search by label
        # Different companies use different labels, so we try multiple patterns
        # Use "^Net cash" to match lines that START with "Net cash" (avoiding "Adjustments to reconcile..." lines)
        operating_cash_flow = extract_value(cash_flow, None, '^net cash (provided by|from) operating activities')
        capital_expenditures = extract_value(cash_flow, 'CapitalExpenses', 'acquisition of property')
        
        # Get the list of year columns (periods)
        # These are the columns like '2024-09-28', '2023-09-30', etc.
        year_cols = [col for col in income.columns if col not in 
                    ['line_item', 'concept', 'label', 'standard_concept', 
                     'level', 'abstract', 'dimension', 'is_breakdown',
                     'dimension_axis', 'dimension_member', 'dimension_member_label',
                     'dimension_label', 'balance', 'weight', 'preferred_sign',
                     'parent_concept', 'parent_abstract_concept']]
        
        # Build a list of dictionaries, one for each period
        metrics_data = []
        
        for period_date in year_cols:
            # Extract values for this period
            # Use .get() to safely get values, returning None if not found
            ni = net_income.get(period_date) if net_income else None
            rev = revenue.get(period_date) if revenue else None
            ta = total_assets.get(period_date) if total_assets else None
            te = total_equity.get(period_date) if total_equity else None
            std = short_term_debt.get(period_date) if short_term_debt else None
            ltd = long_term_debt.get(period_date) if long_term_debt else None
            c = cash.get(period_date) if cash else None
            ocf = operating_cash_flow.get(period_date) if operating_cash_flow else None
            capex = capital_expenditures.get(period_date) if capital_expenditures else None
            
            # Calculate derived metrics
            # Total debt = short-term debt + long-term debt
            total_debt = None
            if std is not None and ltd is not None:
                total_debt = std + ltd
            elif std is not None:
                total_debt = std
            elif ltd is not None:
                total_debt = ltd
            
            # Net debt = total debt - cash
            net_debt = None
            if total_debt is not None and c is not None:
                net_debt = total_debt - c
            
            # Free cash flow = operating cash flow - capital expenditures
            free_cash_flow = None
            if ocf is not None and capex is not None:
                # Note: capex is usually negative in cash flow statements
                # So we subtract it (which adds the absolute value)
                free_cash_flow = ocf - capex
            
            # Net profit margin = net income / revenue
            net_profit_margin = None
            if ni is not None and rev is not None and rev != 0:
                net_profit_margin = ni / rev
            
            # ROE = net income / total equity
            roe = None
            if ni is not None and te is not None and te != 0:
                roe = ni / te
            
            # ROA = net income / total assets
            roa = None
            if ni is not None and ta is not None and ta != 0:
                roa = ni / ta
            
            # Debt to equity ratio = total debt / total equity
            debt_to_equity = None
            if total_debt is not None and te is not None and te != 0:
                debt_to_equity = total_debt / te
            
            # Create a dictionary for this period with all metrics
            period_metrics = {
                'period_end_date': period_date,
                'net_income': ni,
                'revenue': rev,
                'free_cash_flow': free_cash_flow,
                'total_debt': total_debt,
                'net_debt': net_debt,
                'net_profit_margin': net_profit_margin,
                'roe': roe,
                'roa': roa,
                'debt_to_equity': debt_to_equity,
                # Also include the raw components for reference
                'total_assets': ta,
                'total_equity': te,
                'cash': c,
                'operating_cash_flow': ocf,
                'capital_expenditures': capex,
            }
            
            # Add this period's metrics to our list
            metrics_data.append(period_metrics)
        
        # Convert the list of dictionaries to a Polars DataFrame
        metrics_df = pl.DataFrame(metrics_data)
        
        # Return the DataFrame
        return metrics_df

    def get_shares_outstanding(self, period: str = 'quarterly',
                              start_date: str = None,
                              end_date: str = None) -> 'pl.DataFrame':
        """
        Retrieve shares outstanding data over time.
        
        Shares outstanding is the total number of shares that exist for a company.
        This is important because:
        - It's used to calculate market cap (price × shares outstanding)
        - It changes when companies buy back shares or issue new shares
        - Decreasing shares = good for shareholders (less dilution)
        - Increasing shares = dilution (your ownership % goes down)
        
        Public float is the number of shares available for public trading
        (excludes shares held by insiders and institutions).
        
        Args:
            period: 'quarterly' for every 3 months, 'annual' for yearly
                   Note: Shares outstanding is typically reported quarterly
            start_date: Optional - only get data from this date forward (YYYY-MM-DD)
            end_date: Optional - only get data up to this date (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame with columns:
            - period_end: Date of the measurement
            - shares_outstanding: Number of shares outstanding
            - fiscal_period: Q1, Q2, Q3, Q4, or FY
            - fiscal_year: The fiscal year
            
        Example:
            # Get quarterly shares outstanding
            shares = analyzer.get_shares_outstanding(period='quarterly')
            
            # See if shares are decreasing (buybacks) or increasing (dilution)
            print(shares[['period_end', 'shares_outstanding']])
        """
        # Import polars and datetime
        import polars as pl
        from datetime import datetime
        
        # Convert date strings to date objects if provided
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None
        
        # Check cache first if enabled
        if self.use_cache:
            cached_data = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='shares_outstanding',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='stock_data',
                period_type=period
            )
            
            if cached_data is not None and len(cached_data) > 0:
                return cached_data
        
        # Fetch from SEC if not cached
        # Get the company facts object
        company = self.data_provider.get_company()
        facts = company.get_facts()
        
        # Get shares outstanding time series
        # This returns a pandas DataFrame with historical data
        shares_df = facts.time_series('EntityCommonStockSharesOutstanding')
        
        # Convert to polars
        df = pl.from_pandas(shares_df)
        
        # Rename columns to be more user-friendly
        df = df.rename({
            'period_end': 'period_end',
            'numeric_value': 'shares_outstanding',
            'fiscal_period': 'fiscal_period',
            'fiscal_year': 'fiscal_year'
        })
        
        # Filter by period type if needed
        if period == 'annual':
            # Keep only FY (fiscal year) rows
            df = df.filter(pl.col('fiscal_period') == 'FY')
        # For quarterly, we keep all rows (Q1, Q2, Q3, Q4, FY)
        
        # Convert period_end to date type if it's a string
        if df['period_end'].dtype == pl.Utf8:
            df = df.with_columns(
                pl.col('period_end').str.strptime(pl.Date, '%Y-%m-%d')
            )
        
        # Save to database for next time
        self.db.save_data(
            ticker=self.ticker,
            data_type='shares_outstanding',
            data=df,
            table='stock_data',
            period_type=period
        )
        
        # Apply date filtering if requested
        if start_date_obj or end_date_obj:
            df = self.db.get_cached_data(
                ticker=self.ticker,
                data_type='shares_outstanding',
                start_date=start_date_obj,
                end_date=end_date_obj,
                table='stock_data',
                period_type=period
            )
        
        return df

    
    def get_stock_splits(self) -> 'pl.DataFrame':
        """
        Retrieve historical stock split events.
        
        Stock splits are when a company divides its existing shares into multiple shares.
        For example, a 2-for-1 split means each share becomes 2 shares (and the price halves).
        
        Why companies do splits:
        - Make shares more affordable for retail investors
        - Increase liquidity (more shares trading)
        - Psychological effect (lower price looks more attractive)
        
        Note: This feature requires parsing 8-K filings or using external data sources.
        The SEC EDGAR database doesn't provide a simple API for stock splits.
        
        Returns:
            Polars DataFrame with columns:
            - date: Date of the split
            - split_ratio: The split ratio (e.g., "2-for-1", "4-for-1")
            - description: Text description of the split
            
        Raises:
            NotImplementedError: This feature is not yet implemented
            
        Example:
            # Get stock splits
            splits = analyzer.get_stock_splits()
            print(splits)
        """
        # Import polars
        import polars as pl
        
        # This feature requires parsing 8-K filings or external data
        # For now, we'll raise NotImplementedError
        raise NotImplementedError(
            "Stock splits data is not yet implemented. "
            "This requires parsing 8-K filings or using external data sources like "
            "Yahoo Finance or Alpha Vantage. "
            "Consider using a financial data API for this feature."
        )
    
    
    def get_current_stock_price(self) -> dict:
        """
        Get current stock price and volume.
        
        This would fetch real-time or recent stock price data.
        
        Note: The SEC EDGAR database doesn't provide real-time stock prices.
        This requires an external data source like:
        - Yahoo Finance API
        - Alpha Vantage API
        - IEX Cloud API
        - Polygon.io API
        
        Returns:
            Dictionary with keys:
            - price: Current stock price
            - volume: Trading volume
            - timestamp: When the price was fetched
            - currency: Currency (usually 'USD')
            
        Raises:
            NotImplementedError: This feature is not yet implemented
            
        Example:
            # Get current price
            price_data = analyzer.get_current_stock_price()
            print(f"Current price: ${price_data['price']:.2f}")
        """
        # This requires an external data source
        raise NotImplementedError(
            "Current stock price data is not yet implemented. "
            "The SEC EDGAR database doesn't provide real-time stock prices. "
            "Consider using a financial data API like Yahoo Finance, "
            "Alpha Vantage, IEX Cloud, or Polygon.io for this feature."
        )

    def get_performance_metrics(self, reference_date: str = None) -> dict:
        """
        Calculate stock performance metrics and compare to S&P 500.
        
        This calculates returns (percentage gains/losses) for your stock
        over various time periods and compares them to the S&P 500 to see if
        you're beating the market.
        
        Requires yfinance: pip install yfinance
        
        Time horizons:
        - 1d: 1 day return
        - 1w: 1 week return
        - 1m: 1 month return
        - 3m: 3 months return
        - 6m: 6 months return
        - 1y: 1 year return
        - 5y: 5 years return
        - since_ipo: Return since company went public
        
        Args:
            reference_date: Date to calculate returns from (YYYY-MM-DD)
                          If None, uses today's date
                          
        Returns:
            Dictionary with stock returns and S&P 500 comparison:
            {
                'stock_returns': {
                    '1d': 0.012,    # 1.2% gain today
                    '1w': 0.034,    # 3.4% gain this week
                    '1m': 0.089,    # 8.9% gain this month
                    # ... more horizons
                },
                'sp500_returns': {
                    '1d': 0.005,    # S&P 500 up 0.5% today
                    '1w': 0.015,    # S&P 500 up 1.5% this week
                    # ... more horizons
                },
                'outperformance': {
                    '1d': 0.007,    # Beat S&P 500 by 0.7% today
                    '1w': 0.019,    # Beat S&P 500 by 1.9% this week
                    # ... more horizons
                }
            }
            
        Example:
            # Get performance metrics
            perf = analyzer.get_performance_metrics()
            
            # Check if beating the market
            if perf['outperformance']['1y'] > 0:
                print("Beating the S&P 500 this year!")
        """
        # Check if yfinance is available
        try:
            import yfinance as yf
        except ImportError:
            raise ImportError(
                "yfinance package is required for performance metrics. "
                "Install it with: pip install yfinance"
            )
        
        from datetime import datetime, timedelta
        
        # Get stock data
        stock = yf.Ticker(self.ticker)
        
        # Determine how much history to fetch based on years parameter
        # Fetch a bit more than needed to ensure we have data
        period = f"{self.years + 2}y" if self.years <= 10 else "max"
        
        try:
            hist = stock.history(period=period)
        except Exception as e:
            raise ValueError(f"Could not fetch price data for {self.ticker}: {e}")
        
        if hist.empty:
            raise ValueError(f"No price data available for {self.ticker}")
        
        # Set reference date
        if reference_date:
            ref_date = datetime.strptime(reference_date, '%Y-%m-%d')
        else:
            ref_date = datetime.now()
        
        # Remove timezone from history index
        hist.index = hist.index.tz_localize(None)
        
        # Find closest date to reference date
        time_diffs = abs(hist.index - ref_date)
        closest_idx = time_diffs.argmin()
        ref_price = hist.iloc[closest_idx]['Close']
        ref_actual_date = hist.index[closest_idx]
        
        # Define time horizons
        horizons = {
            '1d': timedelta(days=1),
            '1w': timedelta(weeks=1),
            '1m': timedelta(days=30),
            '3m': timedelta(days=90),
            '6m': timedelta(days=180),
            '1y': timedelta(days=365),
            '5y': timedelta(days=365*5)
        }
        
        # Add since_ipo if we have IPO year
        info = self.company_info
        if info.get('ipo_year'):
            # Use the earliest date in our history as proxy for IPO
            # (actual IPO might be earlier than EDGAR filings)
            horizons['since_ipo'] = ref_actual_date - hist.index[0]
        
        # Calculate stock returns
        stock_returns = {}
        for horizon_name, horizon_delta in horizons.items():
            start_date = ref_actual_date - horizon_delta
            
            # Check if we have enough history
            if start_date < hist.index[0]:
                stock_returns[horizon_name] = None
                continue
            
            # Find closest date in history
            time_diffs = abs(hist.index - start_date)
            start_idx = time_diffs.argmin()
            start_price = hist.iloc[start_idx]['Close']
            
            # Calculate return
            ret = (ref_price - start_price) / start_price
            stock_returns[horizon_name] = ret
        
        # Get S&P 500 returns for comparison
        from company_analyzer.market_index import MarketIndexProvider
        market = MarketIndexProvider()
        
        try:
            # Convert reference_date to date object if provided
            ref_date_obj = ref_date.date() if reference_date else None
            sp500_returns = market.get_sp500_returns(reference_date=ref_date_obj)
        except Exception as e:
            # If S&P 500 data fails, just return stock returns
            sp500_returns = {k: None for k in stock_returns.keys()}
        
        # Calculate outperformance
        outperformance = {}
        for horizon in stock_returns.keys():
            stock_ret = stock_returns.get(horizon)
            sp500_ret = sp500_returns.get(horizon)
            
            if stock_ret is not None and sp500_ret is not None:
                outperformance[horizon] = stock_ret - sp500_ret
            else:
                outperformance[horizon] = None
        
        return {
            'stock_returns': stock_returns,
            'sp500_returns': sp500_returns,
            'outperformance': outperformance
        }
    
    def get_momentum_indicators(self) -> dict:
        """
        Calculate technical momentum indicators for the stock.
        
        Momentum indicators help identify if a stock is trending up or down
        and whether it might be overbought (due for a drop) or oversold
        (due for a bounce).
        
        Requires yfinance: pip install yfinance
        
        Common indicators:
        - MA50: 50-day moving average (short-term trend)
        - MA200: 200-day moving average (long-term trend)
        - RSI: Relative Strength Index (0-100, overbought/oversold)
        
        Returns:
            Dictionary with stock and S&P 500 indicators:
            {
                'stock': {
                    'current_price': 150.23,
                    'ma_50': 148.67,
                    'ma_200': 145.12,
                    'rsi': 62.5,
                    'trend': 'bullish'
                },
                'sp500': {
                    'current_price': 4500.23,
                    'ma_50': 4450.67,
                    'ma_200': 4300.12,
                    'rsi': 58.3,
                    'trend': 'bullish'
                }
            }
            
        Example:
            # Get momentum indicators
            indicators = analyzer.get_momentum_indicators()
            
            # Check if stock is overbought
            if indicators['stock']['rsi'] > 70:
                print("Stock might be overbought - consider waiting")
        """
        # Check if yfinance is available
        try:
            import yfinance as yf
        except ImportError:
            raise ImportError(
                "yfinance package is required for momentum indicators. "
                "Install it with: pip install yfinance"
            )
        
        # Get stock data
        stock = yf.Ticker(self.ticker)
        hist = stock.history(period="1y")
        
        if hist.empty:
            raise ValueError(f"No price data available for {self.ticker}")
        
        # Remove timezone
        hist.index = hist.index.tz_localize(None)
        
        # Calculate current price
        current_price = hist.iloc[-1]['Close']
        
        # Calculate moving averages
        ma_50 = hist['Close'].rolling(window=50).mean().iloc[-1] if len(hist) >= 50 else None
        ma_200 = hist['Close'].rolling(window=200).mean().iloc[-1] if len(hist) >= 200 else None
        
        # Calculate RSI
        rsi = self._calculate_rsi(hist['Close']) if len(hist) >= 14 else None
        
        # Determine trend
        trend = None
        if ma_50 is not None and ma_200 is not None:
            if current_price > ma_50 > ma_200:
                trend = 'bullish'
            elif current_price < ma_50 < ma_200:
                trend = 'bearish'
            else:
                trend = 'neutral'
        
        stock_indicators = {
            'current_price': current_price,
            'ma_50': ma_50,
            'ma_200': ma_200,
            'rsi': rsi,
            'trend': trend
        }
        
        # Get S&P 500 indicators for comparison
        from company_analyzer.market_index import MarketIndexProvider
        market = MarketIndexProvider()
        
        try:
            sp500_indicators = market.get_sp500_indicators()
        except Exception as e:
            sp500_indicators = None
        
        return {
            'stock': stock_indicators,
            'sp500': sp500_indicators
        }
    
    def _calculate_rsi(self, prices, period=14):
        """
        Calculate Relative Strength Index (RSI).
        
        RSI measures momentum on a scale of 0-100.
        > 70 = overbought, < 30 = oversold
        """
        # Calculate price changes
        deltas = prices.diff()
        
        # Separate gains and losses
        gains = deltas.where(deltas > 0, 0)
        losses = -deltas.where(deltas < 0, 0)
        
        # Calculate average gains and losses
        avg_gains = gains.rolling(window=period).mean()
        avg_losses = losses.rolling(window=period).mean()
        
        # Calculate RS and RSI
        rs = avg_gains / avg_losses
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.iloc[-1]

    def get_shareholder_metrics(self, period: str = 'annual') -> 'pl.DataFrame':
        """
        Calculate shareholder-friendly metrics.
        
        These metrics show how well a company treats its shareholders:
        - Dividends: Cash paid to shareholders (good!)
        - Share buybacks: Company buying its own stock (reduces shares, good!)
        - Share issuance: Company selling new shares (dilutes ownership, bad!)
        
        Why these matter:
        - Dividends = Direct cash return to shareholders
        - Buybacks = Increases your ownership % and earnings per share
        - Issuance = Dilutes your ownership % (you own less of the company)
        
        Best case: High dividends + buybacks, zero issuance
        Worst case: No dividends, no buybacks, lots of issuance
        
        Args:
            period: 'annual' for yearly data, 'quarterly' for every 3 months
            
        Returns:
            Polars DataFrame with columns:
            - period_end_date: The period date
            - dividends_paid: Cash paid as dividends
            - share_buybacks: Cash spent buying back shares
            - share_issuance: Cash received from issuing new shares
            - net_shareholder_return: Dividends + buybacks - issuance
            - dividend_yield: Dividends / market cap (requires current price)
            - payout_ratio: Dividends / net income
            
        Note: dividend_yield requires current stock price (not available from SEC)
        
        Example:
            # Get shareholder metrics
            metrics = analyzer.get_shareholder_metrics(period='annual')
            
            # Check if company is shareholder-friendly
            latest = metrics[0]
            if latest['share_buybacks'] > 0 and latest['share_issuance'] == 0:
                print("Company is buying back shares - shareholder friendly!")
        """
        # Import polars
        import polars as pl
        
        # Get cash flow statement
        cash_flow = self.get_cash_flow_statement(period=period)
        
        # Get income statement for net income (for payout ratio)
        income = self.get_income_statement(period=period)
        
        # Helper function to extract values (reuse from get_key_metrics)
        def extract_value(df: pl.DataFrame, standard_concept: str, label_contains: str = None):
            """Extract a single value from a financial statement."""
            # Try standard_concept first
            if standard_concept:
                filtered = df.filter(pl.col('standard_concept') == standard_concept)
                if len(filtered) > 0:
                    row = filtered[0]
                    year_cols = [col for col in df.columns if col not in 
                                ['line_item', 'concept', 'label', 'standard_concept', 
                                 'level', 'abstract', 'dimension', 'is_breakdown',
                                 'dimension_axis', 'dimension_member', 'dimension_member_label',
                                 'dimension_label', 'balance', 'weight', 'preferred_sign',
                                 'parent_concept', 'parent_abstract_concept']]
                    return {col: row[col][0] for col in year_cols}
            
            # Try label search
            if label_contains:
                filtered = df.filter(pl.col('label').str.contains(f'(?i){label_contains}'))
                if len(filtered) > 0:
                    row = filtered[0]
                    year_cols = [col for col in df.columns if col not in 
                                ['line_item', 'concept', 'label', 'standard_concept', 
                                 'level', 'abstract', 'dimension', 'is_breakdown',
                                 'dimension_axis', 'dimension_member', 'dimension_member_label',
                                 'dimension_label', 'balance', 'weight', 'preferred_sign',
                                 'parent_concept', 'parent_abstract_concept']]
                    return {col: row[col][0] for col in year_cols}
            
            return None
        
        # Extract the values we need
        # From cash flow statement
        dividends = extract_value(cash_flow, None, '^Payments for dividends and dividend equivalents$')
        buybacks = extract_value(cash_flow, 'EquityExpenseIncome', '^Repurchases of common stock$')
        # Note: Share issuance in cash flow is usually for debt, not equity
        # We'll look for equity issuance specifically
        issuance = extract_value(cash_flow, None, 'Proceeds from.*issuance.*stock')
        
        # From income statement
        net_income = extract_value(income, 'NetIncome')
        
        # Get year columns
        year_cols = [col for col in cash_flow.columns if col not in 
                    ['line_item', 'concept', 'label', 'standard_concept', 
                     'level', 'abstract', 'dimension', 'is_breakdown',
                     'dimension_axis', 'dimension_member', 'dimension_member_label',
                     'dimension_label', 'balance', 'weight', 'preferred_sign',
                     'parent_concept', 'parent_abstract_concept']]
        
        # Build metrics for each period
        metrics_data = []
        
        for period_date in year_cols:
            # Extract values for this period
            div = dividends.get(period_date) if dividends else None
            bb = buybacks.get(period_date) if buybacks else None
            iss = issuance.get(period_date) if issuance else None
            ni = net_income.get(period_date) if net_income else None
            
            # Calculate net shareholder return
            # Dividends + buybacks - issuance
            net_return = 0
            if div is not None:
                net_return += div
            if bb is not None:
                net_return += bb
            if iss is not None:
                net_return -= iss
            
            # Calculate payout ratio (dividends / net income)
            payout_ratio = None
            if div is not None and ni is not None and ni != 0:
                payout_ratio = div / ni
            
            # Note: dividend_yield requires current stock price
            # dividend_yield = annual_dividend / (current_price * shares_outstanding)
            # We can't calculate this without external price data
            
            period_metrics = {
                'period_end_date': period_date,
                'dividends_paid': div,
                'share_buybacks': bb,
                'share_issuance': iss if iss else 0,  # Default to 0 if not found
                'net_shareholder_return': net_return,
                'payout_ratio': payout_ratio,
                'dividend_yield': None,  # Requires current price (not available)
                'net_income': ni,  # Include for reference
            }
            
            metrics_data.append(period_metrics)
        
        # Convert to DataFrame
        metrics_df = pl.DataFrame(metrics_data)
        
        return metrics_df

    def get_competitors(self) -> list:
        """
        Get list of competitor ticker symbols in the same industry.
        
        This would identify companies in the same industry as the current company
        so you can compare performance, metrics, and strategies.
        
        Returns:
            List of competitor ticker symbols
            Example: ['MSFT', 'GOOGL', 'META', 'AMZN'] for AAPL
            
        Raises:
            NotImplementedError: This feature requires industry classification
            
        Example:
            # Get competitors
            competitors = analyzer.get_competitors()
            print(f"Competitors: {competitors}")
        """
        raise NotImplementedError(
            "Competitor identification is not yet implemented. "
            "This requires industry classification and company listings. "
            "\n\nTo implement this feature, you could:"
            "\n1. Use company.industry from edgar to find similar companies"
            "\n2. Query SEC EDGAR for companies with same SIC code"
            "\n3. Use external APIs like:"
            "\n   - Yahoo Finance (yfinance) - get industry peers"
            "\n   - Financial Modeling Prep API"
            "\n   - Alpha Vantage API"
        )
    
    def compare_with_competitors(self, competitors: list, metrics: list) -> 'pl.DataFrame':
        """
        Compare metrics with competitor companies.
        
        This creates a comparison table showing how your company stacks up
        against competitors on key metrics.
        
        Args:
            competitors: List of competitor ticker symbols
                        Example: ['MSFT', 'GOOGL', 'META']
            metrics: List of metric names to compare
                    Example: ['net_profit_margin', 'roe', 'debt_to_equity']
                    
        Returns:
            Polars DataFrame with companies as rows, metrics as columns
            
        Example:
            # Compare with competitors
            comparison = analyzer.compare_with_competitors(
                competitors=['MSFT', 'GOOGL'],
                metrics=['net_profit_margin', 'roe']
            )
            print(comparison)
        """
        import polars as pl
        
        # This is implementable! Create analyzers for each competitor
        # and fetch their metrics
        
        comparison_data = []
        
        # Add current company
        try:
            current_metrics = self.get_key_metrics(period='annual')
            latest = current_metrics[0]
            
            row = {'ticker': self.ticker}
            for metric in metrics:
                if metric in latest:
                    row[metric] = latest[metric][0]
                else:
                    row[metric] = None
            
            comparison_data.append(row)
        except Exception as e:
            print(f"Error getting metrics for {self.ticker}: {e}")
        
        # Add competitors
        for competitor_ticker in competitors:
            try:
                competitor = CompanyAnalyzer(
                    competitor_ticker,
                    db_path=self.db.db_path,
                    use_cache=self.use_cache
                )
                
                competitor_metrics = competitor.get_key_metrics(period='annual')
                latest = competitor_metrics[0]
                
                row = {'ticker': competitor_ticker}
                for metric in metrics:
                    if metric in latest:
                        row[metric] = latest[metric][0]
                    else:
                        row[metric] = None
                
                comparison_data.append(row)
            except Exception as e:
                print(f"Error getting metrics for {competitor_ticker}: {e}")
        
        # Convert to DataFrame
        comparison_df = pl.DataFrame(comparison_data)
        
        return comparison_df
