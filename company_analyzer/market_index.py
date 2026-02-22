"""Market index provider for S&P 500 comparison data."""

# Import statements
from typing import Dict, Optional  # For type hints
from datetime import date, datetime, timedelta  # For working with dates
import os  # For environment variables


class MarketIndexProvider:
    """
    Provider for market index data (S&P 500) for comparison purposes.
    
    This class fetches S&P 500 data to compare individual stock performance
    against the broader market using the yfinance package.
    
    Why compare to S&P 500?
    - It's the most common benchmark for US stocks
    - Represents ~80% of US stock market value
    - If your stock returns 10% but S&P 500 returns 15%, you underperformed
    - If your stock returns 10% but S&P 500 returns 5%, you outperformed!
    
    Requirements:
    - yfinance package must be installed: pip install yfinance
    
    Example usage:
        provider = MarketIndexProvider()
        returns = provider.get_sp500_returns()
        print(f"S&P 500 1-year return: {returns['1y']:.2%}")
    """
    
    def __init__(self, db_path: str = "~/.company-analyzer/companies.db"):
        """
        Initialize the market index provider.
        
        Args:
            db_path: Path to database for caching index data
                    Default: ~/.company-analyzer/companies.db
        """
        # Store the database path for future caching
        self.db_path = db_path
        
        # Check if yfinance is available
        try:
            import yfinance as yf
            self.yf = yf
            self._yfinance_available = True
        except ImportError:
            self.yf = None
            self._yfinance_available = False
    
    def _check_yfinance(self):
        """Check if yfinance is available, raise error if not."""
        if not self._yfinance_available:
            raise ImportError(
                "yfinance package is required for market index data. "
                "Install it with: pip install yfinance"
            )
    
    def get_sp500_returns(self, 
                         reference_date: Optional[date] = None) -> Dict[str, float]:
        """
        Calculate S&P 500 returns for various time horizons.
        
        This calculates percentage returns for the S&P 500 over different
        time periods (1 day, 1 week, 1 month, etc.) so you can compare your
        stock's performance against the market.
        
        Args:
            reference_date: Date to calculate returns from
                          If None, uses today's date
                          
        Returns:
            Dictionary mapping time horizon to percentage return:
            {
                '1d': 0.005,    # 0.5% return over 1 day
                '1w': 0.012,    # 1.2% return over 1 week
                '1m': 0.035,    # 3.5% return over 1 month
                '3m': 0.089,    # 8.9% return over 3 months
                '6m': 0.145,    # 14.5% return over 6 months
                '1y': 0.234,    # 23.4% return over 1 year
                '5y': 0.987     # 98.7% return over 5 years
            }
            
        Example:
            # Get S&P 500 returns as of today
            returns = provider.get_sp500_returns()
            
            # Get S&P 500 returns as of specific date
            from datetime import date
            returns = provider.get_sp500_returns(
                reference_date=date(2024, 1, 1)
            )
        """
        self._check_yfinance()
        
        # Use SPY (S&P 500 ETF) as proxy for S&P 500
        spy = self.yf.Ticker("SPY")
        
        # Set reference date
        if reference_date is None:
            ref_date = datetime.now()
        else:
            ref_date = datetime.combine(reference_date, datetime.min.time())
        
        # Get historical data (fetch more than needed to ensure we have data)
        hist = spy.history(period="10y")
        
        if hist.empty:
            raise ValueError("Could not fetch S&P 500 data from yfinance")
        
        # Find the closest date to reference date
        hist.index = hist.index.tz_localize(None)  # Remove timezone
        time_diffs = abs(hist.index - ref_date)
        closest_idx = time_diffs.argmin()
        ref_price = hist.iloc[closest_idx]['Close']
        ref_actual_date = hist.index[closest_idx]
        
        # Calculate returns for different horizons
        horizons = {
            '1d': timedelta(days=1),
            '1w': timedelta(weeks=1),
            '1m': timedelta(days=30),
            '3m': timedelta(days=90),
            '6m': timedelta(days=180),
            '1y': timedelta(days=365),
            '5y': timedelta(days=365*5)
        }
        
        returns = {}
        for horizon_name, horizon_delta in horizons.items():
            # Calculate the start date for this horizon
            start_date = ref_actual_date - horizon_delta
            
            # Find closest date in history
            if start_date < hist.index[0]:
                # Not enough history
                returns[horizon_name] = None
                continue
            
            time_diffs = abs(hist.index - start_date)
            start_idx = time_diffs.argmin()
            start_price = hist.iloc[start_idx]['Close']
            
            # Calculate return
            ret = (ref_price - start_price) / start_price
            returns[horizon_name] = ret
        
        return returns
    
    def get_sp500_indicators(self, 
                            reference_date: Optional[date] = None) -> Dict[str, float]:
        """
        Calculate technical indicators for the S&P 500.
        
        Technical indicators help identify trends and momentum in the market.
        Common indicators include:
        - MA50: 50-day moving average (short-term trend)
        - MA200: 200-day moving average (long-term trend)
        - RSI: Relative Strength Index (overbought/oversold indicator)
        
        When price > MA50 > MA200: Strong uptrend (bullish)
        When price < MA50 < MA200: Strong downtrend (bearish)
        RSI > 70: Overbought (might go down soon)
        RSI < 30: Oversold (might go up soon)
        
        Args:
            reference_date: Date to calculate indicators for
                          If None, uses today's date
                          
        Returns:
            Dictionary with indicator values:
            {
                'current_price': 450.23,
                'ma_50': 445.67,      # 50-day moving average
                'ma_200': 430.12,     # 200-day moving average
                'rsi': 62.5,          # Relative Strength Index (0-100)
                'trend': 'bullish'    # Overall trend assessment
            }
            
        Example:
            # Get current S&P 500 indicators
            indicators = provider.get_sp500_indicators()
            
            if indicators['rsi'] > 70:
                print("Market is overbought - might see a pullback")
            elif indicators['rsi'] < 30:
                print("Market is oversold - might see a bounce")
        """
        self._check_yfinance()
        
        # Use SPY (S&P 500 ETF) as proxy for S&P 500
        spy = self.yf.Ticker("SPY")
        
        # Get historical data for calculations
        hist = spy.history(period="1y")
        
        if hist.empty:
            raise ValueError("Could not fetch S&P 500 data from yfinance")
        
        # Set reference date
        if reference_date is None:
            ref_date = datetime.now()
        else:
            ref_date = datetime.combine(reference_date, datetime.min.time())
        
        # Find the closest date
        hist.index = hist.index.tz_localize(None)
        time_diffs = abs(hist.index - ref_date)
        closest_idx = time_diffs.argmin()
        
        # Get data up to reference date
        hist_up_to_ref = hist.iloc[:closest_idx+1]
        
        # Calculate current price
        current_price = hist_up_to_ref.iloc[-1]['Close']
        
        # Calculate moving averages
        ma_50 = hist_up_to_ref['Close'].rolling(window=50).mean().iloc[-1] if len(hist_up_to_ref) >= 50 else None
        ma_200 = hist_up_to_ref['Close'].rolling(window=200).mean().iloc[-1] if len(hist_up_to_ref) >= 200 else None
        
        # Calculate RSI (simple implementation)
        rsi = self._calculate_rsi(hist_up_to_ref['Close']) if len(hist_up_to_ref) >= 14 else None
        
        # Determine trend
        trend = None
        if ma_50 is not None and ma_200 is not None:
            if current_price > ma_50 > ma_200:
                trend = 'bullish'
            elif current_price < ma_50 < ma_200:
                trend = 'bearish'
            else:
                trend = 'neutral'
        
        return {
            'current_price': current_price,
            'ma_50': ma_50,
            'ma_200': ma_200,
            'rsi': rsi,
            'trend': trend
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
