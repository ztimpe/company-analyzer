"""Unit tests for CompanyAnalyzer."""

import pytest
import os
from company_analyzer import CompanyAnalyzer
from company_analyzer.exceptions import InvalidTickerError


# Set up SEC identity for tests
# We need this for the DataProvider to work
@pytest.fixture(autouse=True)
def setup_identity():
    """Set up SEC identity for all tests."""
    os.environ['EDGAR_IDENTITY'] = "Test User test@example.com"


def test_analyzer_initialization():
    """Test that CompanyAnalyzer initializes correctly."""
    # Use in-memory database for testing (faster, no files created)
    analyzer = CompanyAnalyzer('AAPL', db_path=':memory:')
    
    # Check that ticker is stored correctly
    assert analyzer.ticker == 'AAPL'
    # Check that use_cache defaults to True
    assert analyzer.use_cache == True
    # Check that database manager was created
    assert analyzer.db is not None
    # Check that data provider was created
    assert analyzer.data_provider is not None


def test_ticker_converted_to_uppercase():
    """Test that lowercase tickers are converted to uppercase."""
    analyzer = CompanyAnalyzer('aapl', db_path=':memory:')
    assert analyzer.ticker == 'AAPL'


def test_invalid_ticker_empty():
    """Test that empty ticker raises InvalidTickerError."""
    with pytest.raises(InvalidTickerError, match="cannot be empty"):
        CompanyAnalyzer('', db_path=':memory:')


def test_invalid_ticker_too_long():
    """Test that ticker longer than 5 characters raises error."""
    with pytest.raises(InvalidTickerError, match="Invalid ticker format"):
        CompanyAnalyzer('TOOLONG', db_path=':memory:')


def test_invalid_ticker_with_numbers():
    """Test that ticker with numbers raises error."""
    with pytest.raises(InvalidTickerError, match="Invalid ticker format"):
        CompanyAnalyzer('AAPL1', db_path=':memory:')


def test_invalid_ticker_with_special_chars():
    """Test that ticker with special characters raises error."""
    with pytest.raises(InvalidTickerError, match="Invalid ticker format"):
        CompanyAnalyzer('AAP-L', db_path=':memory:')


def test_invalid_ticker_not_string():
    """Test that non-string ticker raises error."""
    with pytest.raises(InvalidTickerError, match="must be a string"):
        CompanyAnalyzer(123, db_path=':memory:')


def test_valid_tickers():
    """Test that various valid ticker formats work."""
    # Single letter
    analyzer1 = CompanyAnalyzer('F', db_path=':memory:')
    assert analyzer1.ticker == 'F'
    
    # Two letters
    analyzer2 = CompanyAnalyzer('GM', db_path=':memory:')
    assert analyzer2.ticker == 'GM'
    
    # Five letters
    analyzer3 = CompanyAnalyzer('GOOGL', db_path=':memory:')
    assert analyzer3.ticker == 'GOOGL'


def test_use_cache_parameter():
    """Test that use_cache parameter is stored correctly."""
    analyzer_with_cache = CompanyAnalyzer('AAPL', db_path=':memory:', use_cache=True)
    assert analyzer_with_cache.use_cache == True
    
    analyzer_no_cache = CompanyAnalyzer('AAPL', db_path=':memory:', use_cache=False)
    assert analyzer_no_cache.use_cache == False


def test_custom_db_path():
    """Test that custom database path is used."""
    import tempfile
    import os
    
    # Create a temporary directory for testing
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test.db')
        analyzer = CompanyAnalyzer('AAPL', db_path=db_path)
        
        # Check that database file was created
        assert os.path.exists(db_path)


# Note: We're not testing actual SEC API calls here because:
# 1. They require real network access
# 2. They're slow
# 3. They could fail if SEC is down
# 4. We don't want to spam the SEC with test requests
# We'll test those in integration tests with real data
