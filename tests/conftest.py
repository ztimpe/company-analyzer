"""Shared pytest fixtures and configuration."""

import pytest
import polars as pl
from datetime import date


@pytest.fixture
def mock_company_data():
    """Mock company information."""
    return {
        'ticker': 'AAPL',
        'name': 'Apple Inc.',
        'sector': 'Technology',
        'industry': 'Consumer Electronics',
        'description': 'Technology company that designs and manufactures consumer electronics.',
        'ipo_year': 1980
    }


@pytest.fixture
def mock_income_statement():
    """Mock income statement data."""
    return pl.DataFrame({
        'period_end_date': [date(2023, 12, 31), date(2022, 12, 31), date(2021, 12, 31)],
        'fiscal_year': [2023, 2022, 2021],
        'fiscal_period': ['FY', 'FY', 'FY'],
        'revenue': [394328000000.0, 365817000000.0, 347155000000.0],
        'cost_of_revenue': [214137000000.0, 201471000000.0, 192266000000.0],
        'gross_profit': [180191000000.0, 164346000000.0, 154889000000.0],
        'operating_expenses': [55013000000.0, 51345000000.0, 47710000000.0],
        'operating_income': [125178000000.0, 113001000000.0, 107179000000.0],
        'net_income': [96995000000.0, 94680000000.0, 89803000000.0],
        'eps_basic': [6.16, 6.15, 5.67],
        'eps_diluted': [6.13, 6.11, 5.61],
    })


@pytest.fixture
def mock_balance_sheet():
    """Mock balance sheet data."""
    return pl.DataFrame({
        'period_end_date': [date(2023, 12, 31), date(2022, 12, 31), date(2021, 12, 31)],
        'fiscal_year': [2023, 2022, 2021],
        'fiscal_period': ['FY', 'FY', 'FY'],
        'cash_and_equivalents': [29965000000.0, 23646000000.0, 34940000000.0],
        'current_assets': [143566000000.0, 135405000000.0, 134836000000.0],
        'total_assets': [352755000000.0, 352583000000.0, 351002000000.0],
        'current_liabilities': [145308000000.0, 153982000000.0, 125481000000.0],
        'long_term_debt': [106000000000.0, 98959000000.0, 109106000000.0],
        'total_liabilities': [290437000000.0, 302083000000.0, 287912000000.0],
        'stockholders_equity': [62318000000.0, 50500000000.0, 63090000000.0],
    })


@pytest.fixture
def mock_cash_flow_statement():
    """Mock cash flow statement data."""
    return pl.DataFrame({
        'period_end_date': [date(2023, 12, 31), date(2022, 12, 31), date(2021, 12, 31)],
        'fiscal_year': [2023, 2022, 2021],
        'fiscal_period': ['FY', 'FY', 'FY'],
        'operating_cash_flow': [110543000000.0, 122151000000.0, 104038000000.0],
        'capex': [-10959000000.0, -10708000000.0, -11085000000.0],
        'free_cash_flow': [99584000000.0, 111443000000.0, 92953000000.0],
        'investing_cash_flow': [-3705000000.0, -22354000000.0, -14545000000.0],
        'financing_cash_flow': [-103510000000.0, -110749000000.0, -93353000000.0],
        'dividends_paid': [-14996000000.0, -14841000000.0, -14467000000.0],
        'share_buybacks': [-77550000000.0, -89402000000.0, -85971000000.0],
        'share_issuance': [0.0, 0.0, 0.0],
    })
