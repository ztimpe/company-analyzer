# Implementation Plan: Company Analyzer

## Overview

This implementation plan breaks down the company-analyzer library into discrete coding tasks. The library will be built incrementally, starting with core infrastructure (database, data provider), then adding financial data retrieval, stock analysis, and finally comparison features. Each major component includes property-based tests to validate correctness.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create Python package structure with `company_analyzer/` directory
  - Set up `pyproject.toml` with dependencies: edgartools, polars, duckdb, python-dateutil
  - Create `__init__.py` files for package imports
  - Set up development dependencies: pytest, hypothesis, black, ruff
  - Create basic README with installation and SEC identity setup instructions
  - _Requirements: 1.5, 1.6_

- [x] 2. Implement database layer
  - [x] 2.1 Create DatabaseManager class with DuckDB connection handling
    - Implement `__init__` with database path handling and connection setup
    - Implement `initialize_schema` to create tables (companies, financial_statements, stock_data, performance_metrics)
    - Add connection pooling and proper resource cleanup
    - _Requirements: 10.1, 10.7_
  
  - [ ]* 2.2 Write property test for database schema initialization
    - **Property 16: Cached data retrieval matches fresh data**
    - **Validates: Requirements 10.1**
  
  - [x] 2.3 Implement data storage methods
    - Implement `save_data` to insert/update data in appropriate tables
    - Handle JSON serialization for flexible data storage
    - Add timestamp tracking for last_updated fields
    - _Requirements: 10.1, 10.3_
  
  - [x] 2.4 Implement data retrieval methods
    - Implement `get_cached_data` with date range filtering
    - Implement `get_cache_metadata` to return cache information
    - Implement `list_all_tickers` to query all cached companies
    - Implement `delete_ticker_data` for cache management
    - _Requirements: 10.2, 10.4, 10.6_
  
  - [ ]* 2.5 Write property tests for database operations
    - **Property 17: Database filtering returns correct subset**
    - **Property 18: Cache metadata accurately reflects stored data**
    - **Validates: Requirements 10.2, 10.4, 10.9**

- [x] 3. Implement data provider layer
  - [x] 3.1 Create DataProvider class with SEC identity handling
    - Implement `__init__` with identity parameter and environment variable fallback
    - Add identity validation and error messages
    - Set up edgartools identity configuration
    - _Requirements: 1.5, 1.6_
  
  - [x] 3.2 Implement company data retrieval
    - Implement `get_company` to fetch Company object from edgartools
    - Extract basic company information (name, sector, industry, description, IPO year)
    - Handle company not found errors
    - _Requirements: 1.1, 1.2, 1.4_
  
  - [x] 3.3 Implement financial statement retrieval
    - Implement `get_financials` for income statement, balance sheet, cash flow
    - Support both annual and quarterly periods
    - Handle missing data gracefully
    - _Requirements: 2.1, 2.2, 2.3, 2.6_
  
  - [x] 3.4 Implement data normalization to polars DataFrames
    - Implement `normalize_financial_data` to convert edgartools data to polars
    - Create consistent schemas for each statement type
    - Handle field name mapping and type conversions
    - Add period identifiers (period_end_date, fiscal_year, fiscal_period)
    - _Requirements: 8.1, 8.4_
  
  - [ ]* 3.5 Write unit tests for data provider error handling
    - Test invalid ticker handling
    - Test missing identity error
    - Test service unavailable scenarios
    - _Requirements: 1.2, 1.3, 1.6, 9.1_

- [x] 4. Implement core CompanyAnalyzer class
  - [x] 4.1 Create CompanyAnalyzer initialization
    - Implement `__init__` with ticker, db_path, use_cache, and identity parameters
    - Initialize DatabaseManager and DataProvider
    - Validate ticker format before external calls
    - Fetch and cache basic company information
    - _Requirements: 1.1, 1.4, 9.4, 10.7, 10.8_
  
  - [ ]* 4.2 Write property tests for initialization
    - **Property 1: Valid ticker initialization succeeds**
    - **Property 2: Invalid ticker raises appropriate error**
    - **Validates: Requirements 1.1, 1.2, 1.4, 9.4**
  
  - [x] 4.3 Implement company_info property
    - Return dictionary with name, sector, industry, description, ipo_year
    - Use cached data if available
    - _Requirements: 1.4_

- [x] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement financial statement methods
  - [x] 6.1 Implement get_income_statement method
    - Check database cache first if use_cache is True
    - Fetch from DataProvider if not cached
    - Save to database after fetching
    - Apply date range filtering if requested
    - Return polars DataFrame with consistent schema
    - _Requirements: 2.1, 2.4, 10.1, 10.2, 10.9_
  
  - [x] 6.2 Implement get_balance_sheet method
    - Follow same caching pattern as income statement
    - Return polars DataFrame with balance sheet schema
    - _Requirements: 2.2, 2.4, 10.1, 10.2, 10.9_
  
  - [x] 6.3 Implement get_cash_flow_statement method
    - Follow same caching pattern
    - Include share_issuance field in schema
    - Return polars DataFrame with cash flow schema
    - _Requirements: 2.3, 2.4, 6.3, 10.1, 10.2, 10.9_
  
  - [ ]* 6.4 Write property tests for financial statements
    - **Property 3: Financial statements return multi-period data**
    - **Property 4: Date range filtering returns only matching periods**
    - **Property 5: Time periods are chronologically ordered**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.6, 8.1, 8.2, 8.3, 8.4**

- [x] 7. Implement key metrics extraction
  - [x] 7.1 Implement get_key_metrics method
    - Extract net income, free cash flow from financial statements
    - Calculate total_debt and net_debt from balance sheet
    - Calculate net_profit_margin (net_income / revenue)
    - Calculate ROE, ROA, debt_to_equity ratios
    - Return polars DataFrame with metrics across all periods
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ]* 7.2 Write property tests for metrics calculation
    - **Property 6: Key metrics available across periods**
    - **Property 7: Derived metrics calculated correctly**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

- [x] 8. Implement stock data methods
  - [x] 8.1 Implement get_shares_outstanding method
    - Retrieve shares outstanding and public float data
    - Return polars DataFrame with date and share counts
    - Support date range filtering
    - _Requirements: 4.1, 4.2_
  
  - [x] 8.2 Implement get_stock_splits method
    - Retrieve historical stock split events
    - Return polars DataFrame with date, split_ratio, description
    - _Requirements: 4.3_
  
  - [x] 8.3 Implement current stock price retrieval
    - Add method to get current price and volume
    - Cache with short TTL (e.g., 15 minutes)
    - _Requirements: 4.4_
  
  - [ ]* 8.4 Write property tests for stock data
    - **Property 8: Stock data available across periods**
    - **Property 9: Stock splits include complete information**
    - **Property 10: Current stock data retrievable**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**

- [x] 9. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 10. Implement S&P 500 comparison module
  - [x] 10.1 Create MarketIndexProvider class
    - Initialize with SPY ticker as S&P 500 proxy
    - Implement caching for S&P 500 data
    - _Requirements: 5.4_
  
  - [x] 10.2 Implement get_sp500_returns method
    - Calculate returns for time horizons: 1d, 1w, 1m, 3m, 6m, 1y, 5y
    - Support custom reference date
    - Return dictionary mapping horizon to percentage return
    - _Requirements: 5.4_
  
  - [x] 10.3 Implement get_sp500_indicators method
    - Calculate moving averages (MA50, MA200)
    - Calculate RSI and other momentum indicators
    - Return dictionary with indicator values
    - _Requirements: 5.4_

- [x] 11. Implement performance metrics methods
  - [x] 11.1 Implement get_performance_metrics method
    - Calculate stock returns for all time horizons (1d, 1w, 1m, 3m, 6m, 1y, 5y, since_ipo)
    - Use IPO year from company info for since_ipo calculation
    - Call MarketIndexProvider to get S&P 500 returns for same periods
    - Return dictionary with stock returns and sp500_comparison
    - Handle insufficient data gracefully (return None for unavailable horizons)
    - _Requirements: 5.1, 5.3, 5.4_
  
  - [x] 11.2 Implement get_momentum_indicators method
    - Calculate technical indicators for the stock
    - Get S&P 500 indicators from MarketIndexProvider
    - Return dictionary with stock indicators and sp500_indicators
    - _Requirements: 5.2, 5.4_
  
  - [ ]* 11.3 Write property tests for performance metrics
    - **Property 11: Performance metrics calculated for available horizons**
    - **Property 12: Momentum indicators calculated from price data**
    - **Validates: Requirements 5.1, 5.2, 5.4**

- [x] 12. Implement shareholder metrics
  - [x] 12.1 Implement get_shareholder_metrics method
    - Extract dividends_paid and share_buybacks from cash flow statement
    - Extract share_issuance from cash flow statement
    - Calculate dividend_yield (annual_dividend / current_price)
    - Calculate payout_ratio (dividends_paid / net_income)
    - Return polars DataFrame with all metrics across periods
    - _Requirements: 6.1, 6.2, 6.3, 6.4_
  
  - [ ]* 12.2 Write property test for shareholder metrics
    - **Property 13: Shareholder metrics available across periods**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**

- [x] 13. Implement competitor analysis
  - [x] 13.1 Implement get_competitors method
    - Query edgartools for companies in same industry
    - Return list of competitor ticker symbols
    - Cache results in database
    - _Requirements: 7.1, 7.4_
  
  - [x] 13.2 Implement compare_with_competitors method
    - Accept list of metric names to compare
    - Create CompanyAnalyzer instances for each competitor
    - Retrieve requested metrics for all companies
    - Return polars DataFrame with companies as rows, metrics as columns
    - _Requirements: 7.2, 7.3_
  
  - [ ]* 13.3 Write property tests for competitor analysis
    - **Property 14: Competitors identified by industry**
    - **Property 15: Competitor comparison includes requested metrics**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.4**

- [x] 14. Implement database management methods
  - [x] 14.1 Implement save_to_database method
    - Accept optional list of data types to save
    - Save specified data types to database
    - Update last_updated timestamps
    - _Requirements: 10.3_
  
  - [x] 14.2 Implement get_cached_data_info method
    - Query database for cache metadata
    - Return dictionary with data types, date ranges, timestamps
    - _Requirements: 10.4_
  
  - [x] 14.3 Implement refresh_data method
    - Accept optional list of data types and force flag
    - Fetch fresh data from external sources
    - Update database with new data
    - _Requirements: 10.5_
  
  - [x] 14.4 Implement static list_cached_companies method
    - Query database for all unique tickers
    - Return list of ticker symbols
    - _Requirements: 10.6_
  
  - [x] 14.5 Implement static export_database method
    - Export database to parquet, CSV, or JSON format
    - Support custom export paths
    - _Requirements: Database export functionality_
  
  - [ ]* 14.6 Write unit tests for database management
    - Test save_to_database with various data types
    - Test get_cached_data_info accuracy
    - Test refresh_data with force flag
    - Test list_cached_companies
    - _Requirements: 10.3, 10.4, 10.5, 10.6_

- [x] 15. Implement error handling and validation
  - [x] 15.1 Create custom exception classes
    - Define CompanyAnalyzerError base class
    - Define CompanyNotFoundError, DataProviderError, InvalidTickerError, InsufficientDataError
    - _Requirements: 9.1_
  
  - [x] 15.2 Add ticker validation
    - Implement _validate_ticker method (1-5 uppercase letters)
    - Call before making external requests
    - _Requirements: 9.4_
  
  - [x] 15.3 Add comprehensive error handling
    - Wrap external API calls with try-except blocks
    - Propagate descriptive error messages
    - Handle rate limiting errors
    - Handle missing data gracefully
    - _Requirements: 9.1, 9.2, 9.3, 9.5_
  
  - [ ]* 15.4 Write unit tests for error handling
    - Test all custom exceptions
    - Test ticker validation edge cases
    - Test error propagation
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

- [x] 16. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 17. Add helper utilities and date filtering
  - [x] 17.1 Implement _filter_by_date_range helper
    - Filter polars DataFrames by start_date and end_date
    - Handle None values for unbounded ranges
    - _Requirements: 2.4, 8.2_
  
  - [x] 17.2 Implement data quality checks
    - Add methods to detect anomalies in numerical data
    - Add warning logging for data quality issues
    - _Requirements: 9.5_

- [x] 18. Create example scripts and documentation
  - [x] 18.1 Create example usage scripts
    - Basic usage example with single company analysis
    - Multi-company comparison example
    - Database management example
    - S&P 500 comparison example
  
  - [x] 18.2 Update README with comprehensive documentation
    - Installation instructions
    - SEC identity setup guide
    - Quick start guide
    - API reference overview
    - Database management guide
  
  - [x] 18.3 Add docstring examples to all public methods
    - Include usage examples in docstrings
    - Show expected return formats

- [x] 19. Final integration and testing
  - [ ]* 19.1 Write integration tests
    - Test end-to-end workflow: initialize → fetch data → cache → retrieve from cache
    - Test multi-company analysis workflow
    - Test database persistence across sessions
  
  - [x] 19.2 Run full test suite and fix any issues
    - Run all unit tests
    - Run all property tests with 100+ iterations
    - Fix any failing tests
  
  - [x] 19.3 Test with real companies
    - Test with various company sizes and industries
    - Verify data accuracy against known values
    - Test edge cases (new IPOs, companies with limited history)

- [x] 20. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with 100+ iterations
- Unit tests validate specific examples and edge cases
- Database caching is central to the design - test thoroughly
- SEC identity configuration is required - provide clear error messages
