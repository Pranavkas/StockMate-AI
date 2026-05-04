
import yfinance as yf
import time
from functools import lru_cache

class StockService:
    """Service to fetch real-time stock prices"""
    
    _cache = {}
    _cache_time = {}
    CACHE_DURATION = 60  # Cache for 60 seconds
    
    # Indian stock symbol mapping (NSE suffix)
    INDIAN_STOCKS = {
        'RELIANCE': 'RELIANCE.NS',
        'TCS': 'TCS.NS',
        'HDFC': 'HDFCBANK.NS',
        'HDFCBANK': 'HDFCBANK.NS',
        'INFY': 'INFY.NS',
        'ICICIBANK': 'ICICIBANK.NS',
        'SBIN': 'SBIN.NS',
        'TATASTEEL': 'TATASTEEL.NS',
        'TATAMOTORS': 'TATAMOTORS.NS',
        'WIPRO': 'WIPRO.NS',
        'AXISBANK': 'AXISBANK.NS',
        'KOTAKBANK': 'KOTAKBANK.NS',
        'BHARTIARTL': 'BHARTIARTL.NS',
        'ITC': 'ITC.NS',
        'HCLTECH': 'HCLTECH.NS',
        'SUNPHARMA': 'SUNPHARMA.NS',
        'MARUTI': 'MARUTI.NS',
        'TITAN': 'TITAN.NS',
        'ASIANPAINT': 'ASIANPAINT.NS',
        'NESTLE': 'NESTLE.NS',
    }
    
    @classmethod
    def get_nse_symbol(cls, symbol: str) -> str:
        """Convert Indian stock symbol to NSE format"""
        symbol_upper = symbol.upper().replace(' ', '').replace('.', '')
        
        # Check if it's an Indian stock
        if symbol_upper in cls.INDIAN_STOCKS:
            return cls.INDIAN_STOCKS[symbol_upper]
        
        # Check if it already has .NS suffix
        if symbol_upper.endswith('.NS'):
            return symbol_upper
        
        # Default to NSE for Indian stocks, otherwise use as is
        return symbol_upper
    
    @classmethod
    def get_current_price(cls, symbol: str) -> float:
        """Get current price for a stock symbol with caching"""
        
        # Clean symbol
        original_symbol = symbol
        symbol = cls.get_nse_symbol(symbol)
        
        # Check cache
        cache_key = symbol
        current_time = time.time()
        
        if cache_key in cls._cache:
            if current_time - cls._cache_time.get(cache_key, 0) < cls.CACHE_DURATION:
                return cls._cache[cache_key]
        
        try:
            # Fetch from Yahoo Finance
            ticker = yf.Ticker(symbol)
            
            # Try multiple methods to get price
            price = None
            
            # Method 1: Try info
            try:
                info = ticker.info
                price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('previousClose')
            except:
                pass
            
            # Method 2: Try history
            if price is None or price == 0:
                try:
                    hist = ticker.history(period='1d')
                    if not hist.empty:
                        price = hist['Close'].iloc[-1]
                except:
                    pass
            
            # Method 3: Try fast info for Indian stocks
            if (price is None or price == 0) and '.NS' in symbol:
                try:
                    ticker = yf.Ticker(symbol.replace('.NS', '-NS'))
                    hist = ticker.history(period='1d')
                    if not hist.empty:
                        price = hist['Close'].iloc[-1]
                except:
                    pass
            
            if price and price > 0:
                cls._cache[cache_key] = round(price, 2)
                cls._cache_time[cache_key] = current_time
                return round(price, 2)
            else:
                return cls._cache.get(cache_key, 0.0)
                
        except Exception as e:
            print(f"Error fetching price for {symbol}: {e}")
            return cls._cache.get(cache_key, 0.0)
    
    @classmethod
    def get_portfolio_prices(cls, holdings: list) -> dict:
        """Get current prices for all holdings"""
        prices = {}
        for holding in holdings:
            symbol = holding.get('symbol')
            if symbol:
                prices[symbol] = cls.get_current_price(symbol)
        return prices
    
    @classmethod
    def calculate_returns(cls, holding: dict, current_price: float) -> dict:
        """Calculate returns for a single holding"""
        shares = float(holding.get('shares', 0))
        buy_price = float(holding.get('buy_price', 0))
        
        invested = shares * buy_price
        current_value = shares * current_price
        profit_loss = current_value - invested
        profit_loss_percent = (profit_loss / invested * 100) if invested > 0 else 0
        
        return {
            'invested': round(invested, 2),
            'current_value': round(current_value, 2),
            'profit_loss': round(profit_loss, 2),
            'profit_loss_percent': round(profit_loss_percent, 2)
        }
