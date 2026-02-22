"""Unit tests for DataProvider."""

import pytest
import os
from company_analyzer.data_provider import DataProvider
from company_analyzer.exceptions import CompanyNotFoundError, InvalidTickerError


def test_data_provider_requires_identity():
    """Test that DataProvider requires SEC identity."""
    # Save current env var if it exists
    old_identity = os.environ.get('EDGAR_IDENTITY')
    
    # Remove the env var temporarily
    if 'EDGAR_IDENTITY' in os.environ:
        del os.environ['EDGAR_IDENTITY']
    
    # Should raise ValueError when no identity provided
    with pytest.raises(ValueError, match="SEC identity is required"):
        DataProvider('AAPL')
    
    # Restore env var
    if old_identity:
        os.environ['EDGAR_IDENTITY'] = old_identity


def test_data_provider_with_identity_parameter():
    """Test that DataProvider works with identity parameter."""
    # This should not raise an error
    provider = DataProvider('AAPL', identity="Test User test@example.com")
    assert provider.ticker == 'AAPL'
    assert provider.identity == "Test User test@example.com"


def test_data_provider_with_env_var():
    """Test that DataProvider works with EDGAR_IDENTITY env var."""
    # Set the env var
    os.environ['EDGAR_IDENTITY'] = "Test User test@example.com"
    
    # This should not raise an error
    provider = DataProvider('AAPL')
    assert provider.ticker == 'AAPL'
    assert provider.identity == "Test User test@example.com"


def test_ticker_converted_to_uppercase():
    """Test that ticker is converted to uppercase."""
    provider = DataProvider('aapl', identity="Test User test@example.com")
    assert provider.ticker == 'AAPL'


# Note: We're not testing actual EDGAR API calls here because:
# 1. They require real network access
# 2. They're slow
# 3. They could fail if SEC is down
# We'll test those in integration tests instead
