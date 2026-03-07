"""Google Finance price fetcher for live Indian stock prices."""
import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Optional, Dict
import logging
from datetime import datetime
import time

logger = logging.getLogger(__name__)

class GoogleFinanceFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Indian stock symbols mapping for Google Finance
        self.symbol_mapping = {
            # Indices
            "NIFTY": "INDEXNSE:.NSEI",
            "SENSEX": "INDEXBOM:.BSESN", 
            "BANKNIFTY": "INDEXNSE:.NSEBANK",
            
            # Banking stocks
            "HDFCBANK": "NSE:HDFCBANK",
            "ICICIBANK": "NSE:ICICIBANK",
            "KOTAKBANK": "NSE:KOTAKBANK",
            "SBIN": "NSE:SBIN",
            "AXISBANK": "NSE:AXISBANK",
            
            # IT stocks
            "TCS": "NSE:TCS",
            "INFY": "NSE:INFY",
            "WIPRO": "NSE:WIPRO",
            "TECHM": "NSE:TECHM",
            "HCLTECH": "NSE:HCLTECH",
            
            # Auto stocks
            "TATAMOTORS": "NSE:TATAMOTORS",
            "MARUTI": "NSE:MARUTI",
            "M&M": "NSE:M&M",
            "HEROMOTOCO": "NSE:HEROMOTOCO",
            "BAJAJ-AUTO": "NSE:BAJAJ-AUTO",
            
            # Energy stocks
            "ONGC": "NSE:ONGC",
            "COALINDIA": "NSE:COALINDIA",
            "BPCL": "NSE:BPCL",
            "IOC": "NSE:IOC",
            "RELIANCE": "NSE:RELIANCE",
            
            # Metals
            "TATASTEEL": "NSE:TATASTEEL",
            "HINDALCO": "NSE:HINDALCO",
            "JSWSTEEL": "NSE:JSWSTEEL",
            "NMDC": "NSE:NMDC",
            
            # Pharma
            "SUNPHARMA": "NSE:SUNPHARMA",
            "DRREDDY": "NSE:DRREDDY",
            "CIPLA": "NSE:CIPLA",
            "LUPIN": "NSE:LUPIN",
            
            # FMCG
            "HINDUNILVR": "NSE:HINDUNILVR",
            "ITC": "NSE:ITC",
            "NESTLEIND": "NSE:NESTLEIND",
            "DABUR": "NSE:DABUR",
            
            # Telecom
            "BHARTIARTL": "NSE:BHARTIARTL",
            "IDEA": "NSE:IDEA",
            "TATACOMM": "NSE:TATACOMM",
            
            # Aviation
            "INDIGO": "NSE:INDIGO",
            "SPICEJET": "NSE:SPICEJET",
            
            # Gold/Jewelry
            "TITAN": "NSE:TITAN",
            "PCJEWELLER": "NSE:PCJEWELLER",
            "MUTHOOTFIN": "NSE:MUTHOOTFIN",
            
            # Infrastructure
            "LT": "NSE:LT",
            "ULTRACEMCO": "NSE:ULTRACEMCO",
            "ACC": "NSE:ACC",
            "AMBUJACEM": "NSE:AMBUJACEM"
        }
    
    def fetch_google_price(self, name: str) -> Optional[float]:
        """Fetch live price from Google Finance."""
        try:
            symbol = self.symbol_mapping.get(name)
            if not symbol:
                logger.warning(f"No Google Finance symbol mapping for {name}")
                return None
            
            # Google Finance URL
            url = f"https://www.google.com/finance/quote/{symbol}"
            
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                logger.error(f"Google Finance request failed for {name}: {response.status_code}")
                return None
            
            # Parse the HTML response
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Look for price data in the page
            price = self._extract_price_from_html(soup, name)
            
            if price:
                logger.info(f"Google Finance price for {name}: ₹{price:.2f}")
                return price
            else:
                logger.warning(f"Could not extract price from Google Finance for {name}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching Google Finance price for {name}: {e}")
            return None
    
    def _extract_price_from_html(self, soup: BeautifulSoup, name: str) -> Optional[float]:
        """Extract price from Google Finance HTML."""
        try:
            # Method 1: Look for data-jsid attribute (most reliable)
            data_element = soup.find('div', {'class': 'YMlKec fxKbKcA'})
            if data_element:
                data_attr = data_element.get('data-jsid')
                if data_attr:
                    # Parse the JSON data
                    try:
                        data_json = json.loads(data_attr.split('";')[0].split(':')[1])
                        if 'l' in data_json and data_json['l'] and len(data_json['l']) > 0:
                            price_data = data_json['l'][0]
                            if 'l' in price_data and len(price_data['l']) > 0:
                                price_info = price_data['l'][0]
                                if 'l' in price_info and len(price_info['l']) > 0:
                                    price_str = price_info['l'][0].get('l', {}).get('l', '0')
                                    if price_str and price_str != '0':
                                        return float(price_str)
                    except (json.JSONDecodeError, KeyError, IndexError) as e:
                        logger.debug(f"Failed to parse Google Finance JSON for {name}: {e}")
            
            # Method 2: Look for price in meta tags or script data
            if not data_element:
                # Find all script tags that might contain price data
                scripts = soup.find_all('script')
                for script in scripts:
                    if script.string:
                        # Look for price patterns in script content
                        price_patterns = [
                            r'"price":\s*([\d,]+\.?\d*)',
                            r'"last":\s*([\d,]+\.?\d*)',
                            r'price:\s*([\d,]+\.?\d*)',
                            rf'{name}["price"]\s*=\s*([\d,]+\.?\d*)',
                            rf'{name}["price"]\\s*=\\s*([\\d,]+\\.?\\d*)',
                            rf'"{name}":\\s*\\{{[^}}]*"price":\\s*"([^"]+)"'
                        ]
                        
                        for pattern in price_patterns:
                            match = re.search(pattern, script.string)
                            if match:
                                try:
                                    return float(match.group(1))
                                except ValueError:
                                    continue
            
            # Method 3: Look for price in the page text (fallback)
            if not data_element:
                page_text = soup.get_text()
                # Look for price patterns in the full page text
                price_patterns = [
                    rf'{name}.*?₹\s*([\d,]+\.?\d*)',
                    rf'{name}.*?([\d,]+\.?\d*)',
                    rf'Current price.*?₹\s*([\d,]+\.?\d*)',
                    rf'price.*?₹\s*([\d,]+\.?\d*)'
                ]
                
                for pattern in price_patterns:
                    match = re.search(pattern, page_text, re.IGNORECASE)
                    if match:
                        try:
                            return float(match.group(1))
                        except ValueError:
                            continue
            
            # Method 4: Look for span elements with price data
            price_spans = soup.find_all('span', {'class': re.compile(r'.*price.*', re.IGNORECASE)})
            for span in price_spans:
                text = span.get_text(strip=True)
                # Extract numbers from text
                price_match = re.search(r'([\d,]+\.?\d*)', text)
                if price_match:
                    try:
                        price = float(price_match.group(1))
                        # Validate reasonable price range
                        if 0.1 < price < 100000:  # Reasonable stock price range
                            return price
                    except ValueError:
                        continue
            
            logger.debug(f"Could not extract price from Google Finance HTML for {name}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting price from HTML for {name}: {e}")
            return None
    
    def fetch_multiple_prices(self, stock_names: list) -> Dict[str, float]:
        """Fetch multiple stock prices from Google Finance."""
        prices = {}
        
        for name in stock_names:
            try:
                price = self.fetch_google_price(name)
                if price:
                    prices[name] = price
                    logger.info(f"Successfully fetched {name}: ₹{price:.2f}")
                else:
                    logger.warning(f"Failed to fetch price for {name}")
            except Exception as e:
                logger.error(f"Error fetching {name}: {e}")
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
        
        logger.info(f"Fetched {len(prices)} prices from Google Finance")
        return prices

# Global instance
google_fetcher = GoogleFinanceFetcher()

def get_google_prices(stock_names: list) -> Dict[str, float]:
    """Get live prices from Google Finance."""
    return google_fetcher.fetch_multiple_prices(stock_names)

def get_google_price(name: str) -> Optional[float]:
    """Get single stock price from Google Finance."""
    return google_fetcher.fetch_google_price(name)
