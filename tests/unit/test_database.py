"""Unit tests for DatabaseManager."""

import pytest
import polars as pl
from datetime import date
from company_analyzer.database import DatabaseManager


@pytest.fixture
def db():
    """Create in-memory database for testing."""
    db = DatabaseManager(':memory:')
    yield db
    db.close()


@pytest.fixture
def sample_dataframe():
    """Sample financial data for testing."""
    return pl.DataFrame({
        'period_end_date': [date(2023, 12, 31), date(2022, 12, 31)],
        'revenue': [100000.0, 90000.0],
        'net_income': [20000.0, 18000.0]
    })


def test_database_initialization(db):
    """Test that database initializes with correct schema."""
    conn = db._ensure_connection()
    
    # Check that tables exist
    tables = conn.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' 
        ORDER BY name
    """).fetchall()
    
    table_names = [t[0] for t in tables]
    assert 'companies' in table_names
    assert 'financial_statements' in table_names
    assert 'stock_data' in table_names
    assert 'performance_metrics' in table_names


def test_save_and_retrieve_company_info(db):
    """Test saving and retrieving company information."""
    company_info = {
        'name': 'Apple Inc.',
        'sector': 'Technology',
        'industry': 'Consumer Electronics',
        'description': 'Tech company',
        'ipo_year': 1980
    }
    
    db.save_company_info('AAPL', company_info)
    retrieved = db.get_company_info('AAPL')
    
    assert retrieved is not None
    assert retrieved['name'] == 'Apple Inc.'
    assert retrieved['sector'] == 'Technology'
    assert retrieved['ipo_year'] == 1980


def test_save_and_retrieve_financial_data(db, sample_dataframe):
    """Test saving and retrieving financial statement data."""
    db.save_data(
        ticker='AAPL',
        data_type='income',
        data=sample_dataframe,
        table='financial_statements',
        period_type='annual'
    )
    
    retrieved = db.get_cached_data(
        ticker='AAPL',
        data_type='income',
        table='financial_statements',
        period_type='annual'
    )
    
    assert retrieved is not None
    assert retrieved.shape == sample_dataframe.shape
    assert retrieved['revenue'].to_list() == [100000.0, 90000.0]


def test_date_filtering(db, sample_dataframe):
    """Test date range filtering on cached data."""
    db.save_data(
        ticker='AAPL',
        data_type='income',
        data=sample_dataframe,
        table='financial_statements',
        period_type='annual'
    )
    
    # Filter to only 2023 data
    retrieved = db.get_cached_data(
        ticker='AAPL',
        data_type='income',
        table='financial_statements',
        period_type='annual',
        start_date=date(2023, 1, 1)
    )
    
    assert retrieved is not None
    assert len(retrieved) == 1
    assert retrieved['period_end_date'][0] == date(2023, 12, 31)


def test_cache_metadata(db, sample_dataframe):
    """Test retrieving cache metadata."""
    # Save some data
    db.save_company_info('AAPL', {'name': 'Apple Inc.', 'sector': 'Technology'})
    db.save_data('AAPL', 'income', sample_dataframe, 'financial_statements', period_type='annual')
    
    metadata = db.get_cache_metadata('AAPL')
    
    assert metadata['ticker'] == 'AAPL'
    assert metadata['company_info'] is not None
    assert len(metadata['financial_statements']) == 1
    assert metadata['financial_statements'][0]['type'] == 'income'


def test_list_all_tickers(db):
    """Test listing all cached tickers."""
    db.save_company_info('AAPL', {'name': 'Apple Inc.'})
    db.save_company_info('MSFT', {'name': 'Microsoft Corp.'})
    db.save_company_info('GOOGL', {'name': 'Alphabet Inc.'})
    
    tickers = db.list_all_tickers()
    
    assert len(tickers) == 3
    assert 'AAPL' in tickers
    assert 'MSFT' in tickers
    assert 'GOOGL' in tickers


def test_delete_ticker_data(db, sample_dataframe):
    """Test deleting all data for a ticker."""
    # Save data
    db.save_company_info('AAPL', {'name': 'Apple Inc.'})
    db.save_data('AAPL', 'income', sample_dataframe, 'financial_statements')
    
    # Verify it exists
    assert db.get_company_info('AAPL') is not None
    
    # Delete it
    db.delete_ticker_data('AAPL')
    
    # Verify it's gone
    assert db.get_company_info('AAPL') is None
    assert db.get_cached_data('AAPL', 'income', table='financial_statements') is None


def test_context_manager(sample_dataframe):
    """Test using DatabaseManager as context manager."""
    with DatabaseManager(':memory:') as db:
        db.save_company_info('AAPL', {'name': 'Apple Inc.'})
        info = db.get_company_info('AAPL')
        assert info is not None
    
    # Connection should be closed after context exit
    assert db._conn is None
