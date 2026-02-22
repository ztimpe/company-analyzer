"""Database management for caching company data."""

# Import statements - these bring in code from other libraries we need
import duckdb  # DuckDB is our database engine (like a mini SQL database)
import polars as pl  # Polars is for working with data tables (DataFrames)
from pathlib import Path  # Path helps us work with file paths in a cross-platform way
from typing import Optional  # Optional lets us say "this could be None"
from datetime import date, datetime  # For working with dates and times
from io import StringIO  # StringIO lets us treat strings like files (useful for JSON)


class DatabaseManager:
    """
    Manages DuckDB database operations for caching company data.
    
    Think of this class as a librarian that:
    - Organizes where data is stored (the database)
    - Saves data to the database (like filing books)
    - Retrieves data from the database (like finding books)
    - Keeps track of what's stored (like a card catalog)
    """
    
    def __init__(self, db_path: str):
        """
        Initialize database manager - this runs when you create a new DatabaseManager.
        
        Args:
            db_path: Where to save the database file on your computer.
                    Example: "~/.company-analyzer/companies.db"
                    Special case: ":memory:" means don't save to disk (temporary)
        """
        # Store the path where our database file will live
        self.db_path = db_path
        
        # Create parent directories if needed (unless in-memory)
        if db_path != ':memory:':  # If we're saving to a real file (not just memory)
            # Convert the path string to a Path object (easier to work with)
            db_file = Path(db_path).expanduser()  # expanduser() converts ~ to /Users/yourname
            # Create any missing folders in the path (parents=True means create all levels)
            # exist_ok=True means "don't error if folder already exists"
            db_file.parent.mkdir(parents=True, exist_ok=True)
            # Convert back to string for DuckDB
            self.db_path = str(db_file)
        
        # Initialize connection and schema
        # _conn will hold our connection to the database (starts as None)
        # The underscore _ prefix means "this is internal, don't use directly"
        self._conn: Optional[duckdb.DuckDBPyConnection] = None
        # Actually connect to the database
        self._connect()
        # Set up the database tables (like creating filing cabinets)
        self.initialize_schema()
    
    def _connect(self) -> None:
        """
        Establish connection to DuckDB database.
        
        Think of this like opening a connection to the database - like opening
        a file before you can read or write to it.
        """
        # Only connect if we don't already have a connection
        if self._conn is None:
            try:
                # duckdb.connect() opens the database file (or creates it if it doesn't exist)
                self._conn = duckdb.connect(self.db_path)
            except Exception as e:
                # Check if it's a lock error
                if "lock" in str(e).lower() or "conflicting" in str(e).lower():
                    raise RuntimeError(
                        f"Database is locked by another process.\n\n"
                        f"This usually happens when you have a Jupyter notebook or another Python script\n"
                        f"using the same database file.\n\n"
                        f"Solutions:\n"
                        f"1. Close any Jupyter notebooks using the database\n"
                        f"2. Restart the kernel in your Jupyter notebook\n"
                        f"3. Close other Python scripts using the database\n"
                        f"4. Use a different database path:\n"
                        f"   CompanyAnalyzer(ticker, db_path='./my_analysis.db')\n\n"
                        f"Database path: {self.db_path}\n"
                        f"Original error: {e}"
                    ) from e
                else:
                    # Re-raise other errors as-is
                    raise
    
    def _ensure_connection(self) -> duckdb.DuckDBPyConnection:
        """
        Make sure we have an active connection and return it.
        
        This is a safety check - if the connection was closed, reopen it.
        Returns the connection so we can use it to run queries.
        """
        # If connection is None (closed or never opened), reconnect
        if self._conn is None:
            self._connect()
        # Return the connection object
        return self._conn
    
    def close(self) -> None:
        """
        Close database connection.
        
        Like closing a file when you're done with it - good practice to free up resources.
        """
        # Only try to close if we have an open connection
        if self._conn is not None:
            self._conn.close()  # Close the connection
            self._conn = None  # Set to None so we know it's closed
    
    def __enter__(self):
        """
        Context manager entry - this runs when you use 'with DatabaseManager(...) as db:'
        
        Context managers are Python's way of saying "do this setup, then cleanup automatically"
        Example: with DatabaseManager(':memory:') as db:
                     # use db here
                 # automatically closes when done
        """
        return self  # Return self so you can use it in the 'as' part
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Context manager exit - this runs when leaving the 'with' block.
        
        The exc_* parameters are for handling errors, but we don't need them here.
        This automatically closes the connection when you're done.
        """
        self.close()  # Close the database connection
    
    def initialize_schema(self) -> None:
        """
        Create database tables if they don't exist.
        
        Think of this as setting up filing cabinets with labeled drawers.
        Each table is like a spreadsheet with specific columns.
        
        Tables we create:
        - companies: Basic company information (name, sector, etc.)
        - financial_statements: Income statement, balance sheet, cash flow data
        - stock_data: Stock-specific data (shares, splits, prices)
        - performance_metrics: Performance and momentum indicators
        """
        # Get our database connection
        conn = self._ensure_connection()
        
        # Companies table - basic company info
        # SQL is the language databases understand
        # CREATE TABLE IF NOT EXISTS means "make this table if it doesn't already exist"
        conn.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                ticker VARCHAR PRIMARY KEY,        -- Stock symbol like "AAPL" (PRIMARY KEY = unique identifier)
                name VARCHAR,                      -- Company name like "Apple Inc."
                sector VARCHAR,                    -- Business sector like "Technology"
                industry VARCHAR,                  -- Specific industry like "Consumer Electronics"
                description TEXT,                  -- Longer text description
                ipo_year INTEGER,                  -- Year company went public (INTEGER = whole number)
                last_updated TIMESTAMP,            -- When we last updated this data
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- When we first saved this (auto-set)
            )
        """)
        
        # Financial statements table - stores all statement types
        # First create a sequence (auto-incrementing number generator) for IDs
        conn.execute("""
            CREATE SEQUENCE IF NOT EXISTS financial_statements_seq
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS financial_statements (
                id INTEGER PRIMARY KEY DEFAULT nextval('financial_statements_seq'),  -- Auto-incrementing ID
                ticker VARCHAR NOT NULL,           -- Stock symbol (NOT NULL = required)
                statement_type VARCHAR NOT NULL,   -- 'income', 'balance', or 'cash_flow'
                period_type VARCHAR NOT NULL,      -- 'annual' or 'quarterly'
                data JSON NOT NULL,                -- The actual financial data (stored as JSON text)
                last_updated TIMESTAMP,            -- When we last updated this
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- When first created
                UNIQUE(ticker, statement_type, period_type)  -- Can't have duplicate combinations
            )
        """)
        
        # Stock data table - shares, splits, prices
        conn.execute("""
            CREATE SEQUENCE IF NOT EXISTS stock_data_seq
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock_data (
                id INTEGER PRIMARY KEY DEFAULT nextval('stock_data_seq'),
                ticker VARCHAR NOT NULL,
                data_type VARCHAR NOT NULL,        -- 'shares', 'splits', or 'current_price'
                data JSON NOT NULL,                -- The actual stock data
                last_updated TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(ticker, data_type)          -- One entry per ticker+data_type combo
            )
        """)
        
        # Performance metrics table
        conn.execute("""
            CREATE SEQUENCE IF NOT EXISTS performance_metrics_seq
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY DEFAULT nextval('performance_metrics_seq'),
                ticker VARCHAR NOT NULL,
                metric_type VARCHAR NOT NULL,      -- 'returns', 'momentum', or 'shareholder'
                data JSON NOT NULL,
                last_updated TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(ticker, metric_type)
            )
        """)
        
        # Create indexes for faster queries
        # An index is like a book's index - helps find things quickly
        # We create indexes on ticker columns since we'll search by ticker a lot
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_financial_statements_ticker 
            ON financial_statements(ticker)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_stock_data_ticker 
            ON stock_data(ticker)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_performance_metrics_ticker 
            ON performance_metrics(ticker)
        """)

    
    def save_data(self, ticker: str, data_type: str, data: pl.DataFrame, 
                  table: str = 'financial_statements', **metadata) -> None:
        """
        Save data to database.
        
        This is like filing a document - we convert the data to a format the database
        understands (JSON), then save it to the right table.
        
        Args:
            ticker: Stock symbol (e.g., 'AAPL')
            data_type: What kind of data (e.g., 'income', 'balance', 'shares')
            data: A Polars DataFrame (like an Excel spreadsheet in Python)
            table: Which database table to save to (default: 'financial_statements')
            **metadata: Extra info like period_type='annual' (** means "any extra keyword arguments")
        """
        # Get our database connection
        conn = self._ensure_connection()
        
        # Convert DataFrame to JSON string
        # JSON is a text format that's easy to store and read back
        # Example: [{"date": "2023-12-31", "revenue": 100000}, ...]
        data_json = data.write_json()
        
        # Get current timestamp (when we're saving this)
        now = datetime.now()
        
        # Decide which table to save to and use the right SQL command
        if table == 'financial_statements':
            # Get period_type from metadata, default to 'annual' if not provided
            # metadata.get('period_type', 'annual') means "get period_type, or use 'annual' if missing"
            period_type = metadata.get('period_type', 'annual')
            
            # Use INSERT ... ON CONFLICT for DuckDB
            # This is an "upsert" - INSERT if new, UPDATE if already exists
            # The ? marks are placeholders that get filled with the values in the list below
            conn.execute("""
                INSERT INTO financial_statements 
                (ticker, statement_type, period_type, data, last_updated)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (ticker, statement_type, period_type) 
                DO UPDATE SET data = EXCLUDED.data, last_updated = EXCLUDED.last_updated
            """, [ticker, data_type, period_type, data_json, now])
            # The list [ticker, data_type, ...] fills in the ? placeholders in order
            # EXCLUDED.data means "use the new data we're trying to insert"
        
        elif table == 'stock_data':
            # Same pattern for stock_data table
            conn.execute("""
                INSERT INTO stock_data 
                (ticker, data_type, data, last_updated)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (ticker, data_type)
                DO UPDATE SET data = EXCLUDED.data, last_updated = EXCLUDED.last_updated
            """, [ticker, data_type, data_json, now])
        
        elif table == 'performance_metrics':
            # Same pattern for performance_metrics table
            conn.execute("""
                INSERT INTO performance_metrics 
                (ticker, metric_type, data, last_updated)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (ticker, metric_type)
                DO UPDATE SET data = EXCLUDED.data, last_updated = EXCLUDED.last_updated
            """, [ticker, data_type, data_json, now])
    
    def get_cached_data(self, ticker: str, data_type: str, 
                       start_date: Optional[date] = None, 
                       end_date: Optional[date] = None,
                       table: str = 'financial_statements',
                       **metadata) -> Optional[pl.DataFrame]:
        """
        Retrieve cached data from database.
        
        This is like looking up a filed document - we search the database for
        what we need, then convert it back from JSON to a DataFrame.
        
        Args:
            ticker: Stock symbol to look up
            data_type: Type of data to retrieve
            start_date: Optional - only get data from this date forward
            end_date: Optional - only get data up to this date
            table: Which database table to search
            **metadata: Extra filters like period_type='annual'
            
        Returns:
            Polars DataFrame with the data, or None if not found
        """
        # Get our database connection
        conn = self._ensure_connection()
        
        # Build query based on which table we're searching
        # We use different SQL for each table because they have different columns
        if table == 'financial_statements':
            # Get period_type from metadata
            period_type = metadata.get('period_type', 'annual')
            # Execute SQL query - SELECT means "get me this data"
            # WHERE means "only rows that match these conditions"
            # fetchone() means "get the first result" (returns None if no results)
            result = conn.execute("""
                SELECT data FROM financial_statements
                WHERE ticker = ? AND statement_type = ? AND period_type = ?
            """, [ticker, data_type, period_type]).fetchone()
        
        elif table == 'stock_data':
            result = conn.execute("""
                SELECT data FROM stock_data
                WHERE ticker = ? AND data_type = ?
            """, [ticker, data_type]).fetchone()
        
        elif table == 'performance_metrics':
            result = conn.execute("""
                SELECT data FROM performance_metrics
                WHERE ticker = ? AND metric_type = ?
            """, [ticker, data_type]).fetchone()
        
        else:
            # If table name doesn't match any of the above, return None
            return None
        
        # If no data found, return None
        if result is None:
            return None
        
        # Parse JSON back to DataFrame
        # result[0] gets the first column from the result (the 'data' column)
        data_json = result[0]
        # StringIO wraps the JSON string so pl.read_json can read it
        # (pl.read_json normally expects a file, StringIO makes a string act like a file)
        df = pl.read_json(StringIO(data_json))
        
        # Convert period_end_date back to date type if it exists
        # When we save to JSON, dates become strings like "2023-12-31"
        # We need to convert them back to actual date objects
        if 'period_end_date' in df.columns:
            # with_columns creates new columns or replaces existing ones
            # pl.col('period_end_date') selects that column
            # .str.to_date() converts string to date
            df = df.with_columns(
                pl.col('period_end_date').str.to_date()
            )
        
        # Apply date filtering if requested and if period_end_date column exists
        if (start_date or end_date) and 'period_end_date' in df.columns:
            # Filter to only rows where date >= start_date
            if start_date:
                # .filter() keeps only rows where the condition is True
                # >= means "greater than or equal to"
                df = df.filter(pl.col('period_end_date') >= start_date)
            # Filter to only rows where date <= end_date
            if end_date:
                df = df.filter(pl.col('period_end_date') <= end_date)
        
        # Return the filtered DataFrame
        return df
    
    def save_company_info(self, ticker: str, info: dict) -> None:
        """
        Save basic company information.
        
        This saves the company's profile (name, sector, etc.) to the companies table.
        
        Args:
            ticker: Stock symbol
            info: Dictionary with company info like {'name': 'Apple Inc.', 'sector': 'Technology', ...}
        """
        # Get database connection
        conn = self._ensure_connection()
        # Get current timestamp
        now = datetime.now()
        
        # Insert or update company info
        # info.get('name') means "get the 'name' value from the dict, or None if missing"
        conn.execute("""
            INSERT INTO companies 
            (ticker, name, sector, industry, description, ipo_year, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (ticker)
            DO UPDATE SET 
                name = EXCLUDED.name,
                sector = EXCLUDED.sector,
                industry = EXCLUDED.industry,
                description = EXCLUDED.description,
                ipo_year = EXCLUDED.ipo_year,
                last_updated = EXCLUDED.last_updated
        """, [
            ticker,
            info.get('name'),          # Get 'name' from dict
            info.get('sector'),        # Get 'sector' from dict
            info.get('industry'),      # Get 'industry' from dict
            info.get('description'),   # Get 'description' from dict
            info.get('ipo_year'),      # Get 'ipo_year' from dict
            now
        ])
    
    def get_company_info(self, ticker: str) -> Optional[dict]:
        """
        Retrieve cached company information.
        
        This looks up a company's profile from the database.
        
        Args:
            ticker: Stock symbol to look up
            
        Returns:
            Dictionary with company info, or None if not found
        """
        # Get database connection
        conn = self._ensure_connection()
        
        # Query for company info
        # SELECT means "get these columns"
        # FROM companies means "from the companies table"
        # WHERE ticker = ? means "only the row matching this ticker"
        result = conn.execute("""
            SELECT name, sector, industry, description, ipo_year, last_updated
            FROM companies
            WHERE ticker = ?
        """, [ticker]).fetchone()  # fetchone() gets first result or None
        
        # If no company found, return None
        if result is None:
            return None
        
        # Convert the result tuple to a dictionary
        # result[0] is name, result[1] is sector, etc. (in the order we SELECTed them)
        return {
            'name': result[0],
            'sector': result[1],
            'industry': result[2],
            'description': result[3],
            'ipo_year': result[4],
            'last_updated': result[5]
        }
    
    def get_cache_metadata(self, ticker: str) -> dict:
        """
        Get metadata about cached data for a ticker.
        
        This tells you what data we have stored for a company and when it was last updated.
        Think of it like checking a filing cabinet to see what folders exist for a company.
        
        Args:
            ticker: Stock symbol to check
            
        Returns:
            Dictionary with information about what's cached and when
        """
        # Get database connection
        conn = self._ensure_connection()
        
        # Start with an empty metadata dictionary
        metadata = {
            'ticker': ticker,
            'company_info': None,           # Will be filled if we have company info
            'financial_statements': [],     # Will be a list of what statements we have
            'stock_data': [],               # Will be a list of what stock data we have
            'performance_metrics': []       # Will be a list of what metrics we have
        }
        
        # Check if we have company info for this ticker
        company = conn.execute("""
            SELECT last_updated FROM companies WHERE ticker = ?
        """, [ticker]).fetchone()
        # If we found company info, add it to metadata
        if company:
            metadata['company_info'] = {'last_updated': company[0]}
        
        # Check what financial statements we have
        # fetchall() gets ALL matching rows (not just first one)
        statements = conn.execute("""
            SELECT statement_type, period_type, last_updated 
            FROM financial_statements 
            WHERE ticker = ?
        """, [ticker]).fetchall()
        # Convert each row to a dictionary and add to list
        # This is a "list comprehension" - a compact way to build a list
        # For each row s, create a dict with type, period, and last_updated
        metadata['financial_statements'] = [
            {'type': s[0], 'period': s[1], 'last_updated': s[2]} 
            for s in statements  # "for s in statements" loops through each row
        ]
        
        # Check what stock data we have
        stock = conn.execute("""
            SELECT data_type, last_updated 
            FROM stock_data 
            WHERE ticker = ?
        """, [ticker]).fetchall()
        # Same pattern - convert rows to list of dicts
        metadata['stock_data'] = [
            {'type': s[0], 'last_updated': s[1]} 
            for s in stock
        ]
        
        # Check what performance metrics we have
        perf = conn.execute("""
            SELECT metric_type, last_updated 
            FROM performance_metrics 
            WHERE ticker = ?
        """, [ticker]).fetchall()
        # Same pattern again
        metadata['performance_metrics'] = [
            {'type': p[0], 'last_updated': p[1]} 
            for p in perf
        ]
        
        # Return the complete metadata dictionary
        return metadata
    
    def list_all_tickers(self) -> list[str]:
        """
        Get list of all tickers with cached data.
        
        This shows you all the companies you have data for.
        Like getting a list of all folders in your filing cabinet.
        
        Returns:
            List of ticker symbols (e.g., ['AAPL', 'GOOGL', 'MSFT'])
        """
        # Get database connection
        conn = self._ensure_connection()
        
        # Get all unique tickers from companies table
        # DISTINCT means "no duplicates"
        # ORDER BY ticker means "sort alphabetically"
        result = conn.execute("""
            SELECT DISTINCT ticker FROM companies
            ORDER BY ticker
        """).fetchall()
        
        # Convert list of tuples to list of strings
        # result is like [('AAPL',), ('GOOGL',), ('MSFT',)]
        # We want just ['AAPL', 'GOOGL', 'MSFT']
        # r[0] gets the first (and only) item from each tuple
        return [r[0] for r in result]
    
    def delete_ticker_data(self, ticker: str) -> None:
        """
        Remove all data for a specific ticker.
        
        This deletes everything we have stored for a company.
        Like removing all folders for a company from the filing cabinet.
        
        Args:
            ticker: Stock symbol to remove
        """
        # Get database connection
        conn = self._ensure_connection()
        
        # Delete from all tables
        # DELETE FROM means "remove rows from this table"
        # WHERE ticker = ? means "only rows matching this ticker"
        conn.execute("DELETE FROM companies WHERE ticker = ?", [ticker])
        conn.execute("DELETE FROM financial_statements WHERE ticker = ?", [ticker])
        conn.execute("DELETE FROM stock_data WHERE ticker = ?", [ticker])
        conn.execute("DELETE FROM performance_metrics WHERE ticker = ?", [ticker])
