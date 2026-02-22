# Learning Journal: Building Company Analyzer

This document tracks key concepts, patterns, and lessons learned while building the company-analyzer library.

---

## Table of Contents
- [Python Concepts](#python-concepts)
- [Database Concepts](#database-concepts)
- [API & Data Fetching](#api--data-fetching)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Common Patterns](#common-patterns)
- [Troubleshooting](#troubleshooting)

---

## Python Concepts

### Environment Variables
**What:** Variables stored outside your code (in `.env` file or system environment)

**Why:** Keep sensitive info (like API keys, identities) out of your code

**How to use:**
```python
import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file
identity = os.getenv('EDGAR_IDENTITY')  # Get the variable
```

**Key lesson:** `.env` files don't load automatically - you must call `load_dotenv()`

---

### Type Hints
**What:** Annotations that tell you what type a variable should be

**Example:**
```python
def greet(name: str) -> str:  # name is a string, returns a string
    return f"Hello {name}"

age: int = 25  # age is an integer
maybe_name: Optional[str] = None  # could be string or None
```

**Why:** Makes code easier to understand and helps catch errors

---

### Properties
**What:** Methods that act like attributes (no parentheses needed)

**Example:**
```python
class Person:
    @property
    def full_name(self) -> str:
        return f"{self.first} {self.last}"

person = Person()
print(person.full_name)  # No () needed!
```

**Why:** Cleaner syntax for computed values

---

### Context Managers
**What:** Objects that automatically clean up resources (using `with` statement)

**Example:**
```python
with DatabaseManager(':memory:') as db:
    db.save_data(...)
# Database automatically closes here
```

**How it works:**
- `__enter__` runs when entering the `with` block
- `__exit__` runs when leaving (even if there's an error)

---

### Regular Expressions (Regex)
**What:** Patterns for matching text

**Example:**
```python
import re
pattern = r'^[A-Z]{1,5}$'  # 1-5 uppercase letters
re.match(pattern, 'AAPL')  # Matches!
re.match(pattern, 'TOOLONG')  # Doesn't match
```

**Pattern breakdown:**
- `^` = start of string
- `[A-Z]` = any uppercase letter
- `{1,5}` = between 1 and 5 times
- `$` = end of string

---

### List Comprehensions
**What:** Compact way to create lists

**Example:**
```python
# Long way
tickers = []
for row in results:
    tickers.append(row[0])

# Short way (list comprehension)
tickers = [row[0] for row in results]
```

**Pattern:** `[expression for item in iterable]`

---

### Dictionary Methods
**What:** Safe ways to access dictionary values

**Example:**
```python
info = {'name': 'Apple', 'sector': None}

# Unsafe - crashes if key missing
name = info['name']

# Safe - returns None if missing
sector = info.get('sector')

# Safe with default
description = info.get('description', 'N/A')
```

---

## Database Concepts

### What is a Database?
Think of it like a filing cabinet:
- **Tables** = Drawers (each holds a specific type of data)
- **Rows** = Individual files
- **Columns** = Fields on each file (name, date, etc.)

---

### SQL Basics
**SQL** = Structured Query Language (how you talk to databases)

**Common commands:**
```sql
-- Create a table (like creating a drawer)
CREATE TABLE companies (
    ticker VARCHAR PRIMARY KEY,
    name VARCHAR
)

-- Insert data (add a file)
INSERT INTO companies (ticker, name) VALUES ('AAPL', 'Apple Inc.')

-- Get data (find files)
SELECT name FROM companies WHERE ticker = 'AAPL'

-- Update data (modify a file)
UPDATE companies SET name = 'Apple' WHERE ticker = 'AAPL'

-- Delete data (remove a file)
DELETE FROM companies WHERE ticker = 'AAPL'
```

---

### Primary Keys
**What:** Unique identifier for each row

**Example:** `ticker VARCHAR PRIMARY KEY`

**Why:** Ensures no duplicate entries and makes lookups fast

---

### Indexes
**What:** Like a book's index - helps find data quickly

**Example:**
```sql
CREATE INDEX idx_ticker ON companies(ticker)
```

**Why:** Without index, database searches every row. With index, it jumps straight to the right row.

---

### Sequences
**What:** Auto-incrementing number generator

**Example:**
```sql
CREATE SEQUENCE my_seq
id INTEGER DEFAULT nextval('my_seq')
```

**Why:** Automatically generates unique IDs (1, 2, 3, ...)

---

### Upsert (INSERT ... ON CONFLICT)
**What:** Insert if new, update if exists

**Example:**
```sql
INSERT INTO companies (ticker, name) VALUES ('AAPL', 'Apple')
ON CONFLICT (ticker) 
DO UPDATE SET name = EXCLUDED.name
```

**Why:** Handles both new and existing data in one command

---

### JSON in Databases
**What:** Store complex data as text

**Why:** Flexible - can store any structure without defining columns

**Example:**
```python
# Store DataFrame as JSON
data_json = df.write_json()
conn.execute("INSERT INTO table (data) VALUES (?)", [data_json])

# Read it back
result = conn.execute("SELECT data FROM table").fetchone()
df = pl.read_json(StringIO(result[0]))
```

---

## API & Data Fetching

### What is an API?
**API** = Application Programming Interface

Think of it like a restaurant:
- You (code) are the customer
- API is the waiter
- Kitchen (server) prepares the data
- Menu (documentation) tells you what you can order

---

### SEC EDGAR
**What:** SEC's database of company financial filings

**Why identity required:** SEC wants to know who's accessing their data (to prevent abuse)

**How to set up:**
```bash
export EDGAR_IDENTITY="Your Name your.email@example.com"
```

---

### Caching
**What:** Storing data locally so you don't have to fetch it again

**Why:**
- Faster (read from disk vs. internet)
- Reduces load on SEC servers
- Works offline

**Pattern:**
```python
# Check cache first
cached = db.get_cached_data(ticker)
if cached:
    return cached

# If not cached, fetch and save
data = fetch_from_api(ticker)
db.save_data(ticker, data)
return data
```

---

## Testing

### Why Test?
- Catch bugs early
- Ensure code works as expected
- Make refactoring safer
- Document how code should work

---

### Test Structure
```python
def test_something():
    # Arrange - set up test data
    analyzer = CompanyAnalyzer('AAPL')
    
    # Act - do the thing you're testing
    result = analyzer.company_info
    
    # Assert - check it worked
    assert result['name'] == 'Apple Inc.'
```

---

### Fixtures
**What:** Reusable test setup

**Example:**
```python
@pytest.fixture
def db():
    """Create test database."""
    db = DatabaseManager(':memory:')
    yield db  # Test runs here
    db.close()  # Cleanup

def test_something(db):  # db fixture injected automatically
    db.save_data(...)
```

---

### In-Memory Databases
**What:** Database that exists only in RAM (not saved to disk)

**Why:** Tests run faster and don't leave files behind

**How:** `DatabaseManager(':memory:')`

---

## Project Structure

### Package Layout
```
company_analyzer/          # Main package
├── __init__.py           # Package initialization (exports)
├── analyzer.py           # Main user-facing class
├── database.py           # Database layer
├── data_provider.py      # API/data fetching
└── exceptions.py         # Custom error types

tests/                    # Test suite
├── unit/                 # Fast tests, no external dependencies
├── property/             # Property-based tests
└── integration/          # Tests with real APIs

examples/                 # Example scripts for learning
```

---

### Import Patterns
```python
# Absolute imports (preferred)
from company_analyzer import CompanyAnalyzer
from company_analyzer.database import DatabaseManager

# Relative imports (within package)
from .database import DatabaseManager
from .exceptions import InvalidTickerError
```

---

## Common Patterns

### Validation Pattern
```python
def _validate_input(self, value):
    """Validate before processing."""
    if not value:
        raise ValueError("Value required")
    if not isinstance(value, str):
        raise TypeError("Must be string")
    # ... more checks
```

**Why:** Fail fast with clear error messages

---

### Lazy Loading Pattern
```python
def __init__(self):
    self._data = None  # Not loaded yet

def get_data(self):
    if self._data is None:  # Load on first access
        self._data = expensive_fetch()
    return self._data
```

**Why:** Don't fetch data until needed

---

### Error Handling Pattern
```python
try:
    result = risky_operation()
except SpecificError as e:
    # Handle specific error
    raise CustomError(f"Friendly message: {e}")
except Exception as e:
    # Catch-all for unexpected errors
    raise CustomError(f"Unexpected error: {e}")
```

**Why:** Convert low-level errors to user-friendly messages

---

## Troubleshooting

### Common Issues

#### "Module not found"
**Problem:** Python can't find the package

**Solutions:**
1. Check you're in the right directory
2. Check virtual environment is activated
3. Run `pip install -e .` to install in development mode

---

#### "Environment variable not set"
**Problem:** Code can't find EDGAR_IDENTITY

**Solutions:**
1. Add to `.env` file: `EDGAR_IDENTITY="Name email"`
2. Load it: `load_dotenv()` at top of script
3. Or export in terminal: `export EDGAR_IDENTITY="..."`

---

#### "Tests using wrong Python"
**Problem:** `pytest` uses system Python instead of venv

**Solution:** Use `python -m pytest` instead of just `pytest`

---

#### "Database locked"
**Problem:** Another process is using the database

**Solutions:**
1. Close other connections
2. Use `:memory:` for tests
3. Use context managers (`with`) to ensure cleanup

---

## Key Takeaways

### Design Principles
1. **Separation of concerns** - Each class has one job
   - DatabaseManager = database operations
   - DataProvider = fetch from API
   - CompanyAnalyzer = coordinate everything

2. **Fail fast** - Validate inputs early

3. **Cache aggressively** - Don't fetch what you already have

4. **Comment extensively** - Future you will thank you

5. **Test thoroughly** - Tests are documentation that runs

---

### Python Best Practices
1. Use type hints
2. Use properties for computed values
3. Use context managers for resources
4. Use list comprehensions for simple loops
5. Use `.get()` for safe dictionary access
6. Validate inputs before processing
7. Handle errors gracefully

---

### Next Steps
As we continue building, we'll add:
- Financial statement retrieval
- Data normalization
- Performance metrics
- Competitor analysis
- Property-based testing

---

*This journal will be updated as we learn more concepts!*


## Data Type Conversion Issues (Task 6)

### Problem: Empty Strings in Numeric Columns
When converting pandas DataFrames to Polars, we got an error:
```
pyarrow.lib.ArrowInvalid: Could not convert '' with type str: tried to convert to double
```

This happened because the financial data from edgar had empty strings (`''`) in columns that should contain numbers.

### Solution: Clean Data Before Conversion
Before converting from pandas to polars, we need to replace empty strings with `None` (null values):

```python
# Get pandas DataFrame from edgar
pandas_df = statement.to_dataframe()

# Replace empty strings with None so numeric conversion works
pandas_df = pandas_df.replace('', None)

# Now convert to polars - this will work!
df = pl.from_pandas(pandas_df)
```

### Why This Works
- Empty strings (`''`) can't be converted to numbers
- `None` (null) is a valid "missing value" that polars understands
- Polars can handle null values in numeric columns

### Key Lesson
When working with real-world data, always expect messy data! Clean it before converting between formats.

## Edgar Package API Structure (Task 6)

### How to Get Financial Statements
The edgar package has a specific structure for accessing financial data:

```python
# Step 1: Get the Company object
company = Company('AAPL')

# Step 2: Get the Financials object (contains all statements)
financials = company.get_financials()  # For annual
# OR
financials = company.get_quarterly_financials()  # For quarterly

# Step 3: Get specific statement from Financials object
income = financials.income_statement()  # Method call, not attribute!
balance = financials.balance_sheet()
cash_flow = financials.cashflow_statement()

# Step 4: Convert to DataFrame
df = income.to_dataframe()
```

### Common Mistake
Don't try to access `company.financials` directly - it doesn't exist!
You must call `company.get_financials()` first.

### Financial Statement Methods
All three statement methods work the same way:
- `financials.income_statement()` - Revenue, expenses, profit
- `financials.balance_sheet()` - Assets, liabilities, equity
- `financials.cashflow_statement()` - Cash in/out

## Caching Pattern for Financial Data (Task 6)

### The Pattern
For each financial statement method, we follow this pattern:

```python
def get_income_statement(self, period='annual'):
    # 1. Check cache first (if enabled)
    if self.use_cache:
        cached = self.db.get_cached_data(...)
        if cached is not None:
            return cached  # Fast! No API call needed
    
    # 2. If not cached, fetch from SEC
    df = self.data_provider.get_financials('income', period)
    
    # 3. Save to database for next time
    self.db.save_data(...)
    
    # 4. Return the data
    return df
```

### Why This Matters
- First call: Slow (fetches from SEC)
- Second call: Fast (reads from local database)
- Saves time and reduces load on SEC servers

### Testing the Cache
Run the same script twice:
```bash
python examples/test_financials.py  # Slow - fetches from SEC
python examples/test_financials.py  # Fast - uses cache!
```


## Extracting Values from DataFrames (Task 7)

### The Challenge
Financial statements have many rows, and we need to extract specific values (like "Net Income" or "Total Assets"). The data structure has:
- A `label` column with human-readable names
- A `standard_concept` column with standardized GAAP names
- Year columns like '2024-09-28' with the actual values

### The Solution: Helper Function
We created an `extract_value()` helper function that:
1. Searches by `standard_concept` first (most reliable)
2. Falls back to searching `label` if needed
3. Returns a dictionary mapping year → value

```python
def extract_value(df, standard_concept, label_contains=None):
    # Try standard_concept first
    filtered = df.filter(pl.col('standard_concept') == standard_concept)
    if len(filtered) > 0:
        row = filtered[0]
        # Get year columns and extract values
        return {col: row[col][0] for col in year_cols}
    
    # Fall back to label search
    if label_contains:
        filtered = df.filter(pl.col('label').str.contains(f'(?i){label_contains}'))
        # ... same logic
```

### Important Lesson: Be Specific with Searches
When searching by label, be specific! We had a bug where searching for "Cash generated by operating activities" matched TWO rows:
1. "Adjustments to reconcile..." (null values)
2. "Cash generated by operating activities" (actual values)

The function took the first match (wrong one!). Solution: Use exact match with `^...$`:
```python
# Bad: matches multiple rows
'Cash generated by operating activities'

# Good: exact match only
'^Cash generated by operating activities$'
```

## Calculating Financial Ratios (Task 7)

### Key Metrics We Calculate

**Raw Values** (extracted from statements):
- Net Income (from income statement)
- Revenue (from income statement)
- Total Assets (from balance sheet)
- Total Equity (from balance sheet)
- Short-term Debt + Long-term Debt = Total Debt (from balance sheet)
- Cash (from balance sheet)
- Operating Cash Flow (from cash flow statement)
- Capital Expenditures (from cash flow statement)

**Derived Metrics** (calculated from raw values):
- Free Cash Flow = Operating Cash Flow - Capital Expenditures
- Net Debt = Total Debt - Cash
- Net Profit Margin = Net Income / Revenue
- ROE (Return on Equity) = Net Income / Total Equity
- ROA (Return on Assets) = Net Income / Total Assets
- Debt to Equity = Total Debt / Total Equity

### Handling Missing Data
Always check for None before calculating:
```python
# Bad: will crash if values are None
free_cash_flow = ocf - capex

# Good: check first
free_cash_flow = None
if ocf is not None and capex is not None:
    free_cash_flow = ocf - capex
```

### Building a DataFrame from Dictionaries
We build a list of dictionaries (one per period), then convert to DataFrame:
```python
metrics_data = []
for period_date in year_cols:
    period_metrics = {
        'period_end_date': period_date,
        'net_income': ni,
        'revenue': rev,
        # ... more metrics
    }
    metrics_data.append(period_metrics)

# Convert list of dicts to DataFrame
metrics_df = pl.DataFrame(metrics_data)
```

## Understanding Financial Metrics (Task 7)

### Profitability Metrics
- **Net Profit Margin**: What % of revenue becomes profit? Higher is better.
  - Apple: 26.92% means for every $100 in sales, $26.92 is profit
- **ROE**: How much profit per dollar of shareholder equity? Higher is better.
  - Apple: 151.91% means $1.52 profit for every $1 of equity (very high!)
- **ROA**: How efficiently does the company use assets? Higher is better.
  - Apple: 31.18% means $0.31 profit for every $1 of assets

### Cash Flow Metrics
- **Free Cash Flow**: Cash available after maintaining/growing the business
  - This is what's left to pay dividends, buy back stock, or save
  - Apple: $98.7B in free cash flow (very healthy!)

### Leverage Metrics
- **Debt to Equity**: How much debt vs equity? Lower is usually better.
  - Apple: 1.17x means $1.17 of debt for every $1 of equity
  - This is moderate leverage (not too high, not zero)
- **Net Debt**: Total debt minus cash
  - Shows "real" debt burden after using cash to pay it off
  - Apple: $50.4B net debt (they have $86.3B debt but $35.9B cash)


## Working with Company Facts API (Task 8)

### The Facts Object
The edgar package provides a `facts` object that contains detailed financial data:

```python
company = Company("AAPL")
facts = company.get_facts()

# Get current values
shares = facts.shares_outstanding  # Returns a float
public_float = facts.public_float  # Returns a float

# Get historical time series
shares_history = facts.time_series('EntityCommonStockSharesOutstanding')
# Returns a pandas DataFrame with columns:
# - period_end: Date
# - numeric_value: The value
# - fiscal_period: Q1, Q2, Q3, Q4, or FY
# - fiscal_year: The year
```

### Converting Pandas to Polars
The edgar package returns pandas DataFrames, but we use polars:

```python
# Get pandas DataFrame from edgar
pandas_df = facts.time_series('EntityCommonStockSharesOutstanding')

# Convert to polars
df = pl.from_pandas(pandas_df)

# Rename columns for clarity
df = df.rename({
    'numeric_value': 'shares_outstanding'
})
```

### Filtering by Period Type
Financial data comes in different periods (Q1, Q2, Q3, Q4, FY):

```python
# Get only annual data (FY = Fiscal Year)
annual_df = df.filter(pl.col('fiscal_period') == 'FY')

# For quarterly, keep all rows (includes Q1, Q2, Q3, Q4, and FY)
quarterly_df = df  # No filter needed
```

### Date Type Conversion
Sometimes dates come as strings and need conversion:

```python
# Check if period_end is a string
if df['period_end'].dtype == pl.Utf8:
    # Convert string to date
    df = df.with_columns(
        pl.col('period_end').str.strptime(pl.Date, '%Y-%m-%d')
    )
```

## Understanding Shares Outstanding (Task 8)

### What is Shares Outstanding?
- Total number of shares that exist for a company
- Used to calculate market cap: Price × Shares Outstanding
- Changes when companies buy back shares or issue new shares

### Why It Matters
- **Decreasing shares** = Buybacks = Good for shareholders
  - Your ownership % increases
  - Earnings per share increases
  - Apple: Down 12% from 16.7B to 14.7B shares (lots of buybacks!)
  
- **Increasing shares** = Dilution = Bad for shareholders
  - Your ownership % decreases
  - Earnings per share decreases
  - Common when companies issue new stock to raise money

### Public Float vs Shares Outstanding
- **Shares Outstanding**: Total shares that exist
- **Public Float**: Shares available for public trading
  - Excludes shares held by insiders and large institutions
  - Usually smaller than shares outstanding

## NotImplementedError for Missing Features (Task 8)

### When to Use NotImplementedError
Some features require external data sources that aren't available in SEC EDGAR:

```python
def get_current_stock_price(self):
    raise NotImplementedError(
        "Current stock price data is not yet implemented. "
        "The SEC EDGAR database doesn't provide real-time stock prices. "
        "Consider using a financial data API like Yahoo Finance..."
    )
```

### Features That Need External APIs
1. **Current Stock Price**: SEC doesn't provide real-time prices
   - Use: Yahoo Finance, Alpha Vantage, IEX Cloud, Polygon.io
   
2. **Stock Splits**: Would require parsing 8-K filings (complex)
   - Use: Yahoo Finance API or manual tracking
   
3. **Intraday Data**: SEC only has quarterly/annual data
   - Use: Real-time data providers

### Why This Approach?
- Be honest about limitations
- Provide helpful error messages
- Suggest alternatives
- Keep the door open for future implementation


## Creating Placeholder Classes with NotImplementedError (Task 10)

### The Strategy
When a feature requires external data sources not available in your primary API (SEC EDGAR), you can:
1. Create the class structure with proper documentation
2. Implement methods that raise NotImplementedError
3. Provide detailed, helpful error messages with implementation guidance

### Why This Approach?
- **Honest about limitations**: Users know what's not available
- **Helpful guidance**: Error messages suggest specific solutions
- **Future-proof**: Easy to implement later without breaking API
- **Complete API surface**: Users can see what features are planned

### Example Implementation

```python
class MarketIndexProvider:
    """Provider for S&P 500 comparison data."""
    
    def __init__(self, db_path: str = "~/.company-analyzer/companies.db"):
        """Initialize with database path for future caching."""
        self.db_path = db_path
    
    def get_sp500_returns(self, reference_date=None):
        """Calculate S&P 500 returns for comparison."""
        raise NotImplementedError(
            "S&P 500 returns calculation is not yet implemented. "
            "This requires historical price data which is not available from SEC EDGAR. "
            "\n\nRecommended implementation approaches:"
            "\n1. Use yfinance package (free): "
            "\n   pip install yfinance"
            "\n   import yfinance as yf"
            "\n   spy = yf.Ticker('SPY')  # S&P 500 ETF as proxy"
            "\n   hist = spy.history(period='5y')"
            # ... more helpful guidance
        )
```

### Benefits of Detailed Error Messages
1. **Actionable**: Users know exactly what to do
2. **Educational**: Explains why it's not available
3. **Specific**: Provides code examples and package names
4. **Multiple options**: Suggests several approaches (free and paid)

### What to Include in Error Messages
- Why the feature isn't available (e.g., "SEC EDGAR doesn't provide real-time prices")
- Recommended data sources with URLs
- Code examples showing how to implement
- Multiple options (free and paid alternatives)
- Package names for easy installation

## Understanding Market Benchmarking (Task 10)

### Why Compare to S&P 500?
The S&P 500 is the standard benchmark for US stock performance:
- Represents ~80% of US stock market value
- Includes 500 large US companies
- Most common comparison point for investors

### Interpreting Performance
- **Stock +10%, S&P 500 +15%**: Underperformed (lost to market)
- **Stock +10%, S&P 500 +5%**: Outperformed (beat the market!)
- **Stock -5%, S&P 500 -10%**: Outperformed (lost less than market)

### Using SPY as a Proxy
SPY is an ETF that tracks the S&P 500:
- Easier to get price data than the index itself
- Trades like a stock (has prices, volume, etc.)
- Very close correlation to actual S&P 500 index
- Available on all major financial data APIs

### Technical Indicators for Market Context
- **MA50 (50-day moving average)**: Short-term trend
- **MA200 (200-day moving average)**: Long-term trend
- **RSI (Relative Strength Index)**: Overbought/oversold indicator
  - RSI > 70: Overbought (might drop soon)
  - RSI < 30: Oversold (might rise soon)
  - RSI 40-60: Neutral

### Trend Analysis
- Price > MA50 > MA200: Strong uptrend (bullish)
- Price < MA50 < MA200: Strong downtrend (bearish)
- MA50 crosses above MA200: "Golden cross" (bullish signal)
- MA50 crosses below MA200: "Death cross" (bearish signal)
