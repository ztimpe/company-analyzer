# Design Document: Company Analyzer

## Overview

The company-analyzer library is a Python package that provides a clean, object-oriented interface for analyzing publicly traded companies. Designed for users with little financial analysis background, the library makes it easy to retrieve and understand company financial data, compare performance against the S&P 500 index, and make informed investment decisions.

The library leverages three key dependencies:

- **edgartools**: For retrieving SEC filings and financial data from EDGAR database
- **polars**: For efficient data manipulation and time-series analysis
- **duckdb**: For local persistence and building a personal company database over time

The design centers around a main `CompanyAnalyzer` class that encapsulates all analysis functionality. The library follows a lazy-loading pattern where data is fetched on-demand, with automatic caching to a local DuckDB database. This allows users to build their own research library of companies over time and retrieve previously fetched data instantly without additional API calls.

A key feature is the built-in S&P 500 comparison capability, which helps users understand how individual stocks perform relative to the broader market index - essential context for evaluating whether active stock picking outperforms passive index fund investing.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Application                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              CompanyAnalyzer (Main API)                  │
│  - Initialization & validation                           │
│  - Coordinate data retrieval                             │
│  - Database management                                   │
└────┬──────────────┬──────────────┬──────────────────────┘
     │              │              │
     ▼              ▼              ▼
┌─────────┐  ┌──────────────┐  ┌──────────────┐
│Financial│  │    Stock     │  │  Competitor  │
│ Module  │  │    Module    │  │    Module    │
└────┬────┘  └──────┬───────┘  └──────┬───────┘
     │              │                  │
     ▼              ▼                  ▼
┌─────────────────────────────────────────────────────────┐
│              Database Layer (DuckDB)                     │
│  - Check for cached data                                 │
│  - Store retrieved data                                  │
│  - Query historical data                                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Data Provider Layer                         │
│  - edgartools wrapper                                    │
│  - Data normalization                                    │
│  - Error handling                                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│         External Data Sources (SEC EDGAR)                │
└─────────────────────────────────────────────────────────┘
```

### Component Responsibilities

1. **CompanyAnalyzer**: Main entry point, manages company context and coordinates between modules
2. **Financial Module**: Handles financial statements and metrics extraction
3. **Stock Module**: Manages stock-specific data (splits, shares, performance)
4. **Competitor Module**: Handles industry analysis and peer comparisons
5. **Market Index Module**: Retrieves and calculates S&P 500 performance metrics for comparison
6. **Database Layer**: Manages DuckDB persistence, caching, and retrieval of historical data
7. **Data Provider Layer**: Abstracts edgartools interactions and normalizes data into polars DataFrames

## Components and Interfaces

### CompanyAnalyzer Class

The main class users interact with:

```python
class CompanyAnalyzer:
    """
    Main analyzer class for company financial analysis.
    
    Attributes:
        ticker: Stock symbol
        company: Company object from edgartools
        db_path: Path to DuckDB database file
        use_cache: Whether to use cached data from database
    """
    
    def __init__(self, ticker: str, db_path: str = "~/.company-analyzer/companies.db", 
                 use_cache: bool = True, identity: str = None):
        """
        Initialize analyzer with a stock ticker.
        
        Args:
            ticker: Valid stock symbol (e.g., 'AAPL')
            db_path: Path to DuckDB database file (default: ~/.company-analyzer/companies.db)
            use_cache: Whether to check database for cached data before fetching (default: True)
            identity: SEC identity string (e.g., "Name email@example.com")
                     If None, will look for EDGAR_IDENTITY environment variable
            
        Raises:
            ValueError: If ticker format is invalid or identity not provided
            CompanyNotFoundError: If ticker not found in EDGAR
            DataProviderError: If EDGAR service unavailable
        """
        pass
    
    @property
    def company_info(self) -> dict:
        """
        Get basic company information.
        
        Returns:
            Dictionary with keys: name, sector, industry, description, ipo_year
        """
        pass
    
    def get_income_statement(self, period: str = 'annual', 
                            start_date: str = None, 
                            end_date: str = None) -> pl.DataFrame:
        """
        Retrieve income statement data.
        
        Args:
            period: 'annual' or 'quarterly'
            start_date: Optional start date (YYYY-MM-DD)
            end_date: Optional end date (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame with columns: [period_end_date, revenue, cost_of_revenue, 
                                           gross_profit, operating_expenses, operating_income,
                                           net_income, eps, ...]
        """
        pass
    
    def get_balance_sheet(self, period: str = 'annual',
                         start_date: str = None,
                         end_date: str = None) -> pl.DataFrame:
        """
        Retrieve balance sheet data.
        
        Returns:
            Polars DataFrame with columns: [period_end_date, total_assets, current_assets,
                                           total_liabilities, current_liabilities, 
                                           stockholders_equity, ...]
        """
        pass
    
    def get_cash_flow_statement(self, period: str = 'annual',
                               start_date: str = None,
                               end_date: str = None) -> pl.DataFrame:
        """
        Retrieve cash flow statement data.
        
        Returns:
            Polars DataFrame with columns: [period_end_date, operating_cash_flow,
                                           investing_cash_flow, financing_cash_flow,
                                           free_cash_flow, capex, ...]
        """
        pass
    
    def get_key_metrics(self, period: str = 'annual',
                       start_date: str = None,
                       end_date: str = None) -> pl.DataFrame:
        """
        Extract key financial metrics across periods.
        
        Returns:
            Polars DataFrame with columns: [period_end_date, net_income, free_cash_flow,
                                           total_debt, net_debt, net_profit_margin, ...]
        """
        pass
    
    def get_shares_outstanding(self, start_date: str = None,
                              end_date: str = None) -> pl.DataFrame:
        """
        Get shares outstanding over time.
        
        Returns:
            Polars DataFrame with columns: [date, shares_outstanding, public_float]
        """
        pass
    
    def get_stock_splits(self) -> pl.DataFrame:
        """
        Get historical stock split events.
        
        Returns:
            Polars DataFrame with columns: [date, split_ratio, description]
        """
        pass
    
    def get_performance_metrics(self) -> dict:
        """
        Calculate stock performance metrics.
        
        Returns:
            Dictionary with keys: ['1d', '1w', '1m', '3m', '6m', '1y', '5y', 'since_ipo']
            Each value is percentage return or None if insufficient data
            Also includes 'sp500_comparison' dict with same time horizons for S&P 500
        """
        pass
    
    def get_momentum_indicators(self) -> dict:
        """
        Calculate momentum indicators for both the stock and S&P 500.
        
        Returns:
            Dictionary with technical indicators (MA50, MA200, RSI, etc.)
            Includes 'sp500_indicators' dict with same indicators for comparison
        """
        pass
    
    def get_shareholder_metrics(self, start_date: str = None,
                               end_date: str = None) -> pl.DataFrame:
        """
        Get shareholder friendliness metrics.
        
        Returns:
            Polars DataFrame with columns: [period_end_date, dividends_paid,
                                           share_buybacks, share_issuance,
                                           dividend_yield, payout_ratio]
        """
        pass
    
    def get_competitors(self) -> list[str]:
        """
        Get list of competitor tickers in same industry.
        
        Returns:
            List of ticker symbols
        """
        pass
    
    def compare_with_competitors(self, metrics: list[str]) -> pl.DataFrame:
        """
        Compare company metrics with competitors.
        
        Args:
            metrics: List of metric names to compare
            
        Returns:
            Polars DataFrame with companies as rows and metrics as columns
        """
        pass
    
    def save_to_database(self, data_types: list[str] = None) -> None:
        """
        Explicitly save data to the local DuckDB database.
        
        Args:
            data_types: List of data types to save (e.g., ['income_statement', 'balance_sheet'])
                       If None, saves all currently loaded data
        """
        pass
    
    def get_cached_data_info(self) -> dict:
        """
        Get information about what data is cached in the database for this ticker.
        
        Returns:
            Dictionary with keys for each data type and values indicating:
            - whether data exists
            - date range of cached data
            - last updated timestamp
        """
        pass
    
    def refresh_data(self, data_types: list[str] = None, force: bool = False) -> None:
        """
        Refresh data from external sources and update database.
        
        Args:
            data_types: List of data types to refresh (if None, refreshes all)
            force: If True, fetch even if recent data exists in cache
        """
        pass
    
    @staticmethod
    def list_cached_companies(db_path: str = "~/.company-analyzer/companies.db") -> list[str]:
        """
        List all companies that have data cached in the database.
        
        Args:
            db_path: Path to DuckDB database file
            
        Returns:
            List of ticker symbols with cached data
        """
        pass
    
    @staticmethod
    def export_database(db_path: str = "~/.company-analyzer/companies.db",
                       export_path: str = None,
                       format: str = 'parquet') -> None:
        """
        Export database to a portable format.
        
        Args:
            db_path: Path to source DuckDB database
            export_path: Path for export (default: same directory as db_path)
            format: Export format ('parquet', 'csv', 'json')
        """
        pass
```

### Data Provider Module

Internal module that wraps edgartools:

```python
class DataProvider:
    """
    Wrapper around edgartools for data retrieval and normalization.
    """
    
    def __init__(self, ticker: str, identity: str = None):
        """
        Initialize with company ticker and SEC identity.
        
        Args:
            ticker: Stock symbol
            identity: SEC identity string (e.g., "Name email@example.com")
                     If None, will look for EDGAR_IDENTITY environment variable
                     
        Raises:
            ValueError: If identity not provided and EDGAR_IDENTITY not set
        """
        pass
    
    def get_company(self) -> Company:
        """Get edgartools Company object."""
        pass
    
    def get_financials(self, statement_type: str, period: str) -> pl.DataFrame:
        """
        Retrieve and normalize financial statement data.
        
        Args:
            statement_type: 'income', 'balance', or 'cash_flow'
            period: 'annual' or 'quarterly'
            
        Returns:
            Normalized polars DataFrame with consistent column names
        """
        pass
    
    def normalize_financial_data(self, raw_data: Any) -> pl.DataFrame:
        """Convert edgartools data structures to polars DataFrame."""
        pass

### Database Manager

Internal module for DuckDB operations:

```python
class DatabaseManager:
    """
    Manages DuckDB database operations for caching company data.
    """
    
    def __init__(self, db_path: str):
        """
        Initialize database manager.
        
        Args:
            db_path: Path to DuckDB database file
        """
        pass
    
    def initialize_schema(self) -> None:
        """Create database tables if they don't exist."""
        pass
    
    def get_cached_data(self, ticker: str, data_type: str, 
                       start_date: date = None, end_date: date = None) -> pl.DataFrame:
        """
        Retrieve cached data from database.
        
        Args:
            ticker: Stock symbol
            data_type: Type of data ('income_statement', 'balance_sheet', etc.)
            start_date: Optional filter
            end_date: Optional filter
            
        Returns:
            Polars DataFrame with cached data, or empty DataFrame if not found
        """
        pass
    
    def save_data(self, ticker: str, data_type: str, data: pl.DataFrame) -> None:
        """
        Save data to database.
        
        Args:
            ticker: Stock symbol
            data_type: Type of data being saved
            data: Polars DataFrame to save
        """
        pass
    
    def get_cache_metadata(self, ticker: str) -> dict:
        """
        Get metadata about cached data for a ticker.
        
        Returns:
            Dictionary with information about what's cached and when
        """
        pass
    
    def list_all_tickers(self) -> list[str]:
        """Get list of all tickers with cached data."""
        pass
    
    def delete_ticker_data(self, ticker: str) -> None:
        """Remove all data for a specific ticker."""
        pass
```
```

### Exception Hierarchy

```python
class CompanyAnalyzerError(Exception):
    """Base exception for company-analyzer library."""
    pass

class CompanyNotFoundError(CompanyAnalyzerError):
    """Raised when ticker symbol not found."""
    pass

class DataProviderError(CompanyAnalyzerError):
    """Raised when external data provider fails."""
    pass

class InvalidTickerError(CompanyAnalyzerError):
    """Raised when ticker format is invalid."""
    pass

class InsufficientDataError(CompanyAnalyzerError):
    """Raised when insufficient data for requested analysis."""
    pass
```

## Data Models

### Financial Statement DataFrame Schema

All financial statement DataFrames follow a consistent structure:

```python
# Income Statement
pl.DataFrame({
    'period_end_date': pl.Date,
    'fiscal_year': pl.Int32,
    'fiscal_period': pl.Utf8,  # 'Q1', 'Q2', 'Q3', 'Q4', 'FY'
    'revenue': pl.Float64,
    'cost_of_revenue': pl.Float64,
    'gross_profit': pl.Float64,
    'operating_expenses': pl.Float64,
    'operating_income': pl.Float64,
    'interest_expense': pl.Float64,
    'income_before_tax': pl.Float64,
    'income_tax_expense': pl.Float64,
    'net_income': pl.Float64,
    'eps_basic': pl.Float64,
    'eps_diluted': pl.Float64,
    'shares_basic': pl.Float64,
    'shares_diluted': pl.Float64
})

# Balance Sheet
pl.DataFrame({
    'period_end_date': pl.Date,
    'fiscal_year': pl.Int32,
    'fiscal_period': pl.Utf8,
    'cash_and_equivalents': pl.Float64,
    'current_assets': pl.Float64,
    'total_assets': pl.Float64,
    'current_liabilities': pl.Float64,
    'long_term_debt': pl.Float64,
    'total_liabilities': pl.Float64,
    'stockholders_equity': pl.Float64,
    'retained_earnings': pl.Float64
})

# Cash Flow Statement
pl.DataFrame({
    'period_end_date': pl.Date,
    'fiscal_year': pl.Int32,
    'fiscal_period': pl.Utf8,
    'operating_cash_flow': pl.Float64,
    'capex': pl.Float64,
    'free_cash_flow': pl.Float64,
    'investing_cash_flow': pl.Float64,
    'financing_cash_flow': pl.Float64,
    'dividends_paid': pl.Float64,
    'share_buybacks': pl.Float64,
    'share_issuance': pl.Float64,  # New shares issued (dilution)
    'debt_issued': pl.Float64,
    'debt_repaid': pl.Float64
})
```

### Key Metrics DataFrame Schema

```python
pl.DataFrame({
    'period_end_date': pl.Date,
    'fiscal_year': pl.Int32,
    'fiscal_period': pl.Utf8,
    'net_income': pl.Float64,
    'free_cash_flow': pl.Float64,
    'total_debt': pl.Float64,
    'net_debt': pl.Float64,  # total_debt - cash
    'net_profit_margin': pl.Float64,  # net_income / revenue
    'roe': pl.Float64,  # return on equity
    'roa': pl.Float64,  # return on assets
    'debt_to_equity': pl.Float64
})
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Valid ticker initialization succeeds

*For any* valid stock ticker symbol, initializing a CompanyAnalyzer should successfully create an instance and retrieve basic company information (name, sector, industry, description, ipo_year) without errors.

**Validates: Requirements 1.1, 1.4**

### Property 2: Invalid ticker raises appropriate error

*For any* invalid ticker format or non-existent ticker symbol, attempting to initialize a CompanyAnalyzer should raise either InvalidTickerError or CompanyNotFoundError with a descriptive message.

**Validates: Requirements 1.2, 9.4**

### Property 3: Financial statements return multi-period data

*For any* valid company and statement type (income statement, balance sheet, cash flow statement), requesting financial data should return a polars DataFrame with data for all available time periods, where each row includes a period identifier (period_end_date, fiscal_year, fiscal_period).

**Validates: Requirements 2.1, 2.2, 2.3, 2.6, 8.1, 8.4**

### Property 4: Date range filtering returns only matching periods

*For any* company, financial dataset, and date range (start_date, end_date), filtering the data should return only records where period_end_date falls within the specified range (inclusive).

**Validates: Requirements 2.4, 8.2**

### Property 5: Time periods are chronologically ordered

*For any* financial dataset returned by the analyzer, the rows should be sorted by period_end_date in chronological order (oldest to newest).

**Validates: Requirements 8.3**

### Property 6: Key metrics available across periods

*For any* company with financial data, requesting key metrics (net income, free cash flow, total debt, net debt, net profit margin) should return values for all available time periods in a structured DataFrame.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4**

### Property 7: Derived metrics calculated correctly

*For any* financial data where input values are present, derived metrics should be calculated correctly according to their formulas:
- net_profit_margin = net_income / revenue
- net_debt = total_debt - cash_and_equivalents
- debt_to_equity = total_debt / stockholders_equity
- dividend_yield = annual_dividend / current_price
- payout_ratio = dividends_paid / net_income

**Validates: Requirements 3.5, 6.3**

### Property 8: Stock data available across periods

*For any* company, requesting stock information (shares outstanding, public float) should return data across multiple time periods with proper period identifiers.

**Validates: Requirements 4.1, 4.2**

### Property 9: Stock splits include complete information

*For any* company with historical stock splits, the splits DataFrame should include all split events with date, split_ratio, and description fields populated.

**Validates: Requirements 4.3**

### Property 10: Current stock data retrievable

*For any* valid ticker, requesting current stock price and trading volume should return non-null numeric values.

**Validates: Requirements 4.4**

### Property 11: Performance metrics calculated for available horizons

*For any* company with sufficient price history, requesting performance metrics should return percentage returns for all time horizons where data is available (1d, 1w, 1m, 3m, 6m, 1y, 5y, since_ipo), with None values only for horizons lacking sufficient history. The response should also include S&P 500 returns for the same time horizons for comparison.

**Validates: Requirements 5.1, 5.4**

### Property 12: Momentum indicators calculated from price data

*For any* company with price history, requesting momentum indicators should return calculated technical indicators (moving averages, RSI) based on available price data, along with the same indicators calculated for the S&P 500 for comparison.

**Validates: Requirements 5.2, 5.4**

### Property 13: Shareholder metrics available across periods

*For any* company, requesting shareholder metrics should return a DataFrame with dividend history, share buyback information, share issuance information, dividend yield, and payout ratio across all available time periods.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4**

### Property 14: Competitors identified by industry

*For any* company, requesting competitors should return a list of ticker symbols for companies in the same industry classification.

**Validates: Requirements 7.1, 7.4**

### Property 15: Competitor comparison includes requested metrics

*For any* company, list of competitor tickers, and list of requested metrics, the comparison DataFrame should include rows for the company and all competitors, with columns for all requested metrics.

**Validates: Requirements 7.2, 7.3**

### Property 16: Cached data retrieval matches fresh data

*For any* company and data type, if data is saved to the database and then retrieved from cache, the cached data should be identical to the original data (excluding metadata like last_updated timestamp).

**Validates: Database persistence correctness**

### Property 17: Database filtering returns correct subset

*For any* cached dataset and date range filter, retrieving data from the database with date filters should return only records within the specified range, matching the behavior of in-memory filtering.

**Validates: Database query correctness**

### Property 18: Cache metadata accurately reflects stored data

*For any* ticker with cached data, the cache metadata should accurately report which data types are available, the date range of data, and the last updated timestamp.

**Validates: Database metadata accuracy**

## Error Handling

### Error Categories

1. **Configuration Errors**
   - Missing SEC identity: Raise `ValueError` with clear instructions on how to provide identity
   - Invalid database path: Raise `ValueError` with path requirements

2. **Initialization Errors**
   - Invalid ticker format: Raise `InvalidTickerError` before making external calls
   - Ticker not found: Raise `CompanyNotFoundError` with ticker symbol in message
   - Service unavailable: Raise `DataProviderError` with service status information

3. **Data Retrieval Errors**
   - Missing data for periods: Return DataFrame with available data, log warning about gaps
   - Insufficient data for calculations: Return None or NaN for affected metrics
   - Rate limiting: Raise `DataProviderError` with rate limit information

4. **Validation Errors**
   - Invalid date formats: Raise `ValueError` with expected format
   - Invalid period type: Raise `ValueError` with valid options
   - Invalid metric names: Raise `ValueError` with available metrics

### Error Handling Strategy

```python
# Ticker validation before external calls
def _validate_ticker(ticker: str) -> None:
    """Validate ticker format (1-5 uppercase letters)."""
    if not ticker or not ticker.isalpha() or not ticker.isupper():
        raise InvalidTickerError(f"Invalid ticker format: {ticker}")
    if len(ticker) > 5:
        raise InvalidTickerError(f"Ticker too long: {ticker}")

# Graceful handling of missing data
def _handle_missing_periods(df: pl.DataFrame, expected_periods: list) -> pl.DataFrame:
    """Log warning about missing periods but return available data."""
    actual_periods = df['period_end_date'].to_list()
    missing = set(expected_periods) - set(actual_periods)
    if missing:
        logger.warning(f"Missing data for periods: {missing}")
    return df

# Wrap external calls with error handling
def _safe_api_call(func, *args, **kwargs):
    """Wrap API calls with error handling."""
    try:
        return func(*args, **kwargs)
    except ConnectionError as e:
        raise DataProviderError(f"Service unavailable: {e}")
    except RateLimitError as e:
        raise DataProviderError(f"Rate limit exceeded: {e}")
    except Exception as e:
        raise DataProviderError(f"Unexpected error: {e}")
```

## Testing Strategy

### Dual Testing Approach

The library will use both unit tests and property-based tests for comprehensive coverage:

**Unit Tests** focus on:
- Specific examples of financial calculations
- Edge cases (empty data, single period, missing fields)
- Error conditions (invalid tickers, service failures)
- Integration between components
- Mock responses from edgartools

**Property-Based Tests** focus on:
- Universal properties that hold across all valid inputs
- Data structure invariants (DataFrame schemas, column presence)
- Calculation correctness across random inputs
- Filtering and sorting behaviors
- Comprehensive input coverage through randomization

### Property-Based Testing Configuration

- **Library**: Use `hypothesis` for property-based testing in Python
- **Iterations**: Minimum 100 iterations per property test
- **Tagging**: Each property test must include a comment referencing the design property

Example property test structure:

```python
from hypothesis import given, strategies as st
import polars as pl

# Feature: company-analyzer, Property 4: Date range filtering returns only matching periods
@given(
    start_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2023, 12, 31)),
    end_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2023, 12, 31))
)
def test_date_range_filtering(start_date, end_date):
    """Property: Filtered data contains only periods within date range."""
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    
    # Test implementation
    analyzer = CompanyAnalyzer('AAPL')
    df = analyzer.get_income_statement(start_date=start_date, end_date=end_date)
    
    # Verify all dates are within range
    assert df.filter(
        (pl.col('period_end_date') < start_date) | 
        (pl.col('period_end_date') > end_date)
    ).height == 0
```

### Test Organization

```
tests/
├── unit/
│   ├── test_initialization.py
│   ├── test_financial_statements.py
│   ├── test_metrics.py
│   ├── test_stock_data.py
│   ├── test_competitors.py
│   └── test_error_handling.py
├── property/
│   ├── test_properties_initialization.py
│   ├── test_properties_financial_data.py
│   ├── test_properties_calculations.py
│   └── test_properties_filtering.py
├── integration/
│   └── test_edgartools_integration.py
└── conftest.py  # Shared fixtures and mock data
```

### Mock Data Strategy

For unit and property tests, create mock responses that simulate edgartools data structures:

```python
# conftest.py
@pytest.fixture
def mock_company_data():
    """Mock company information."""
    return {
        'ticker': 'AAPL',
        'name': 'Apple Inc.',
        'sector': 'Technology',
        'industry': 'Consumer Electronics',
        'description': 'Technology company...'
    }

@pytest.fixture
def mock_income_statement():
    """Mock income statement data."""
    return pl.DataFrame({
        'period_end_date': [date(2023, 12, 31), date(2022, 12, 31)],
        'fiscal_year': [2023, 2022],
        'fiscal_period': ['FY', 'FY'],
        'revenue': [394328000000, 365817000000],
        'net_income': [96995000000, 94680000000],
        # ... more fields
    })
```

## Implementation Notes

### SEC Identity Configuration

The SEC requires users to identify themselves when accessing EDGAR data. The library supports two ways to provide identity:

1. **Environment Variable** (Recommended for development):
```bash
export EDGAR_IDENTITY="Your Name your.email@example.com"
```

2. **Direct Parameter**:
```python
analyzer = CompanyAnalyzer("AAPL", identity="Your Name your.email@example.com")
```

The library will check for identity in this order:
1. `identity` parameter passed to `CompanyAnalyzer.__init__()`
2. `EDGAR_IDENTITY` environment variable
3. If neither is found, raise `ValueError` with instructions

Example implementation:
```python
import os
from edgartools import set_identity

class DataProvider:
    def __init__(self, ticker: str, identity: str = None):
        # Get identity from parameter or environment
        identity = identity or os.getenv('EDGAR_IDENTITY')
        
        if not identity:
            raise ValueError(
                "SEC identity required. Either:\n"
                "1. Pass identity parameter: CompanyAnalyzer('AAPL', identity='Name email@example.com')\n"
                "2. Set environment variable: export EDGAR_IDENTITY='Name email@example.com'"
            )
        
        # Set identity for edgartools
        set_identity(identity)
        self.ticker = ticker
```

### S&P 500 Data Retrieval

For S&P 500 comparison metrics, the library will use the ticker symbol "^GSPC" (Yahoo Finance convention) or "SPY" (S&P 500 ETF) as a proxy:

```python
class MarketIndexProvider:
    """Handles S&P 500 index data retrieval."""
    
    def __init__(self):
        self.sp500_ticker = "SPY"  # Use SPY ETF as S&P 500 proxy
        self._cache = {}
    
    def get_sp500_returns(self, time_horizons: list[str], reference_date: date = None) -> dict:
        """
        Calculate S&P 500 returns for specified time horizons.
        
        Args:
            time_horizons: List like ['1d', '1w', '1m', '3m', '6m', '1y', '5y']
            reference_date: Date to calculate returns from (default: today)
            
        Returns:
            Dictionary mapping time horizon to percentage return
        """
        pass
    
    def get_sp500_indicators(self) -> dict:
        """Calculate technical indicators for S&P 500."""
        pass
```

### Caching Strategy

The library uses DuckDB for persistent caching to minimize API calls and build a personal research database:

```python
class CompanyAnalyzer:
    def __init__(self, ticker: str, db_path: str = "~/.company-analyzer/companies.db", 
                 use_cache: bool = True):
        self.ticker = ticker
        self.db = DatabaseManager(db_path)
        self.use_cache = use_cache
        self.db.initialize_schema()
    
    def get_income_statement(self, period='annual', start_date=None, end_date=None):
        # Check database first if caching is enabled
        if self.use_cache:
            cached_data = self.db.get_cached_data(
                self.ticker, 
                f'income_statement_{period}',
                start_date,
                end_date
            )
            if not cached_data.is_empty():
                return cached_data
        
        # Fetch from external source if not cached
        df = self._fetch_income_statement(period)
        
        # Save to database for future use
        self.db.save_data(self.ticker, f'income_statement_{period}', df)
        
        # Apply date filtering if requested
        if start_date or end_date:
            df = self._filter_by_date_range(df, start_date, end_date)
        
        return df
```

### Database Schema

DuckDB tables for storing company data:

```sql
-- Company metadata
CREATE TABLE IF NOT EXISTS companies (
    ticker VARCHAR PRIMARY KEY,
    name VARCHAR,
    sector VARCHAR,
    industry VARCHAR,
    description TEXT,
    ipo_year INTEGER,
    last_updated TIMESTAMP
);

-- Financial statements (normalized structure for all statement types)
CREATE TABLE IF NOT EXISTS financial_statements (
    ticker VARCHAR,
    statement_type VARCHAR,  -- 'income', 'balance', 'cash_flow'
    period_type VARCHAR,     -- 'annual', 'quarterly'
    period_end_date DATE,
    fiscal_year INTEGER,
    fiscal_period VARCHAR,
    data JSON,               -- Store all metrics as JSON for flexibility
    last_updated TIMESTAMP,
    PRIMARY KEY (ticker, statement_type, period_type, period_end_date)
);

-- Stock data
CREATE TABLE IF NOT EXISTS stock_data (
    ticker VARCHAR,
    data_type VARCHAR,       -- 'shares', 'splits', 'price'
    date DATE,
    data JSON,
    last_updated TIMESTAMP,
    PRIMARY KEY (ticker, data_type, date)
);

-- Performance metrics
CREATE TABLE IF NOT EXISTS performance_metrics (
    ticker VARCHAR,
    calculation_date DATE,
    time_horizon VARCHAR,    -- '1d', '1w', '1m', etc.
    return_pct DOUBLE,
    sp500_return_pct DOUBLE,
    last_updated TIMESTAMP,
    PRIMARY KEY (ticker, calculation_date, time_horizon)
);
```

### Data Normalization

edgartools returns data in various formats. The DataProvider layer normalizes everything to polars DataFrames:

```python
def normalize_financial_data(self, raw_data, statement_type):
    """
    Convert edgartools financial data to normalized DataFrame.
    
    Handles:
    - Different field names across statement types
    - Missing fields (fill with None)
    - Type conversions (strings to numbers)
    - Date parsing
    """
    # Implementation will map edgartools field names to our schema
    # and ensure consistent column names and types
    pass
```

### Dependency Management

```toml
# pyproject.toml
[project]
name = "company-analyzer"
version = "0.1.0"
dependencies = [
    "edgartools>=2.0.0",
    "polars>=0.20.0",
    "duckdb>=0.9.0",
    "python-dateutil>=2.8.0"
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "hypothesis>=6.0.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0",
    "ruff>=0.1.0"
]
```
