"""Advanced Indian Stock Market Analyzer with Real-time Prediction Engine."""
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import logging
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class MarketPrediction:
    stock: str
    signal: str  # BUY/SELL/HOLD
    reason: str
    horizon: str  # Intraday/Short-term/Long-term
    confidence: float
    price_target: Optional[float] = None
    current_price: Optional[float] = None
    price_source: Optional[str] = None  # Track price source
    dip_buy: Optional[float] = None  # Dip buy price
    return_pct: Optional[str] = None  # Return percentage

class AdvancedMarketAnalyzer:
    def __init__(self):
        self.base_url = "https://www.nseindia.com"
        self.news_sources = [
            "https://economictimes.indiatimes.com/markets",
            "https://www.moneycontrol.com/news/business/markets/",
            "https://www.business-standard.com/markets",
            "https://www.livemint.com/market/",
            "https://www.reuters.com/world/india",
            "https://www.bbc.com/news/business",
            "https://www.cnbc.com/india"
        ]
        
        # Indian stock symbols
        self.indices = {
            "NIFTY": "^NSEI",
            "SENSEX": "^BSESN", 
            "BANKNIFTY": "^NSEBANK"
        }
        
        # Key Indian stocks across sectors
        self.stocks = {
            # Banking
            "HDFCBANK": "HDFCBANK.NS",
            "ICICIBANK": "ICICIBANK.NS",
            "KOTAKBANK": "KOTAKBANK.NS",
            "SBIN": "SBIN.NS",
            "AXISBANK": "AXISBANK.NS",
            
            # IT
            "TCS": "TCS.NS",
            "INFY": "INFY.NS",
            "WIPRO": "WIPRO.NS",
            "TECHM": "TECHM.NS",
            "HCLTECH": "HCLTECH.NS",
            
            # Auto
            "TATAMOTORS": "TATAMOTORS.NS",
            "MARUTI": "MARUTI.NS",
            "M&M": "M&M.NS",
            "HEROMOTOCO": "HEROMOTOCO.NS",
            "BAJAJ-AUTO": "BAJAJ-AUTO.NS",
            
            # Energy/Oil
            "ONGC": "ONGC.NS",
            "COALINDIA": "COALINDIA.NS",
            "BPCL": "BPCL.NS",
            "IOC": "IOC.NS",
            "RELIANCE": "RELIANCE.NS",
            
            # Metals
            "TATASTEEL": "TATASTEEL.NS",
            "HINDALCO": "HINDALCO.NS",
            "JSWSTEEL": "JSWSTEEL.NS",
            "NMDC": "NMDC.NS",
            
            # Pharma
            "SUNPHARMA": "SUNPHARMA.NS",
            "DRREDDY": "DRREDDY.NS",
            "CIPLA": "CIPLA.NS",
            "LUPIN": "LUPIN.NS",
            
            # FMCG
            "HINDUNILVR": "HINDUNILVR.NS",
            "ITC": "ITC.NS",
            "NESTLEIND": "NESTLEIND.NS",
            "DABUR": "DABUR.NS",
            
            # Telecom
            "BHARTIARTL": "BHARTIARTL.NS",
            "IDEA": "IDEA.NS",
            "TATACOMM": "TATACOMM.NS",
            
            # Aviation
            "INDIGO": "INDIGO.NS",
            "SPICEJET": "SPICEJET.NS",
            
            # Gold/Jewelry
            "TITAN": "TITAN.NS",
            "PCJEWELLER": "PCJEWELLER.NS",
            "MUTHOOTFIN": "MUTHOOTFIN.NS",
            
            # Infrastructure
            "LT": "LT.NS",
            "ULTRACEMCO": "ULTRACEMCO.NS",
            "ACC": "ACC.NS",
            "AMBUJACEM": "AMBUJACEM.NS",
        }
        
        # Global indicators that impact Indian markets
        self.global_indicators = {
            "crude_oil": "CL=F",
            "gold": "GC=F", 
            "silver": "SI=F",
            "usd_inr": "USDINR=X",
            "snp500": "^GSPC",
            "nasdaq": "^IXIC"
        }
        
        # Cache for predictions
        self.predictions_cache = {
            "intraday": {},
            "short_term": {},
            "long_term": {},
            "indices": {}
        }
        
        # News cache
        self.news_cache = []
        self.last_news_update = None
        
        # Data storage
        self.data_dir = Path("market_data")
        self.data_dir.mkdir(exist_ok=True)
        
    def fetch_real_time_prices(self) -> Dict[str, float]:
        """Return no prices until the verified Upstox collector is integrated."""
        self.price_sources = {}
        logger.warning("DATA UNAVAILABLE: legacy analyzer has no verified market-data source")
        return {}
    
    def fetch_price_with_validation(self, symbol: str, name: str, asset_type: str) -> tuple[Optional[float], str]:
        """Legacy provider integrations are disabled pending Upstox ingestion."""
        logger.warning("DATA UNAVAILABLE for %s: no verified source is configured", name)
        return None, "unavailable"
    
    def _fetch_real_time_price(self, symbol: str, name: str) -> Optional[float]:
        """Disabled until the verified Upstox collector is integrated."""
        logger.warning("DATA UNAVAILABLE for %s: no verified quote source is configured", name)
        return None
    
    def _fetch_intraday_price(self, symbol: str, name: str) -> Optional[float]:
        """Disabled until verified intraday candles are integrated."""
        return None
    
    def _fetch_daily_price(self, symbol: str, name: str) -> Optional[float]:
        """Disabled until verified daily candles are integrated."""
        return None
    
    def _fetch_historical_price(self, symbol: str, name: str) -> Optional[float]:
        """Historical prices are not current quote fallbacks."""
        return None
    
    def validate_price(self, price: float, name: str, asset_type: str) -> bool:
        """Validate price accuracy and reasonableness."""
        if not price or price <= 0:
            return False
        
        # Check for reasonable price ranges based on asset type
        if asset_type == "stock":
            # Stock-specific validation with updated ranges
            sector = self.get_stock_sector(name)
            price_ranges = {
                "Banking": (100, 5000),
                "IT": (200, 5000),
                "Auto": (100, 20000),
                "Energy": (50, 5000),
                "Metals": (50, 10000),
                "Pharma": (100, 10000),
                "Aviation": (10, 10000),
                "Gold": (10, 5000),
                "Telecom": (5, 2000),
                "Infrastructure": (100, 15000)
            }
            
            # Special validation for specific stocks with known price ranges
            special_ranges = {
                "PCJEWELLER": (70, 120),  # PC Jeweller typically ₹70-120
                "IDEA": (6, 15),        # IDEA typically ₹6-15
                "SPICEJET": (50, 80),    # SpiceJet typically ₹50-80
                "SUZLON": (15, 25),       # Suzlon typically ₹15-25
                "RPOWER": (10, 20),        # Reliance Power typically ₹10-20
                "JPPOWER": (8, 15),        # Jaiprakash Power typically ₹8-15
                "VTL": (20, 35),           # VTL typically ₹20-35
                "RCOM": (10, 20),         # Reliance Comm typically ₹10-20
                "HFCL": (35, 55),          # HFCL typically ₹35-55
                "TATATEL": (30, 45),       # Tata Tele typically ₹30-45
                "YESBANK": (18, 28),       # Yes Bank typically ₹18-28
                "DISHTV": (25, 40),        # Dish TV typically ₹25-40
                "MANINFRA": (35, 55),      # Man Infra typically ₹35-55
                "GMRINFRA": (35, 50),     # GMR Infra typically ₹35-50
                "NCC": (25, 40),           # NCC typically ₹25-40
                "IVRCL": (15, 25),         # IVRCL typically ₹15-25
                "HCC": (20, 35),           # HCC typically ₹20-35
                "JISLJALEQS": (12, 25),    # JISL Jaleqs typically ₹12-25
                "TRIDENT": (35, 50),        # Trident typically ₹35-50
                "BOMDYEING": (25, 40),    # Bombay Dyeing typically ₹25-40
                "CENTURYTEX": (40, 60),    # Century Textiles typically ₹40-60
                "ARVIND": (30, 50),        # Arvind typically ₹30-50
                "FORTIS": (350, 500),      # Fortis typically ₹350-500
                "MUTHOOTFIN": (2000, 3000), # Muthoot Finance typically ₹2000-3000
                "RELIGOLD": (1800, 2800), # Reliance Gold typically ₹1800-2800
                "PCJEWELLER": (70, 120),   # PC Jeweller typically ₹70-120
                "TANLA": (25, 40)          # Tanla typically ₹25-40
            }
            
            # Check special ranges first, then sector ranges
            if name in special_ranges:
                min_price, max_price = special_ranges[name]
                if not (min_price <= price <= max_price):
                    logger.warning(f"Price {price} out of special range for {name} (should be {min_price}-{max_price})")
                    return False
            elif sector in price_ranges:
                min_price, max_price = price_ranges[sector]
                if not (min_price <= price <= max_price):
                    logger.warning(f"Price {price} out of range for {name} ({sector})")
                    return False
        
        elif asset_type == "index":
            # Index validation (NIFTY, SENSEX, BANKNIFTY)
            if not (1000 <= price <= 50000):
                logger.warning(f"Index price {price} out of range for {name}")
                return False
        
        return True
    
    def fetch_latest_news(self) -> List[Dict]:
        """Return no headlines until a documented news API is integrated."""
        logger.warning("DATA UNAVAILABLE: legacy HTML news scraping is disabled")
        self.news_cache = []
        self.last_news_update = None
        return []
    
    def analyze_news_impact(self, headline: str) -> float:
        """Analyze the potential market impact of a news headline."""
        headline_lower = headline.lower()
        
        # High impact keywords
        high_impact = ['war', 'conflict', 'crisis', 'emergency', 'scandal', 'fraud', 
                      'bankruptcy', 'crash', 'recession', 'inflation', 'interest rate']
        
        # Medium impact keywords  
        medium_impact = ['budget', 'policy', 'regulation', 'merger', 'acquisition', 
                        'earnings', 'profit', 'loss', 'growth', 'decline']
        
        # Positive keywords
        positive = ['rise', 'gain', 'growth', 'boost', 'surge', 'rally', 'bull', 
                   'positive', 'strong', 'record', 'milestone']
        
        # Negative keywords
        negative = ['fall', 'drop', 'decline', 'crash', 'slump', 'bear', 'negative', 
                   'weak', 'concern', 'fear', 'panic']
        
        impact_score = 0.5  # Base impact
        
        # Check for high/medium impact
        for word in high_impact:
            if word in headline_lower:
                impact_score += 0.3
                
        for word in medium_impact:
            if word in headline_lower:
                impact_score += 0.2
        
        # Check sentiment
        positive_count = sum(1 for word in positive if word in headline_lower)
        negative_count = sum(1 for word in negative if word in headline_lower)
        
        if positive_count > negative_count:
            impact_score += 0.1
        elif negative_count > positive_count:
            impact_score -= 0.1
        
        return min(max(impact_score, 0), 1)  # Clamp between 0 and 1
    
    def generate_index_predictions(self, prices: Dict, news: List[Dict]) -> List[MarketPrediction]:
        """Generate predictions for major indices."""
        predictions = []
        
        for index_name in self.indices.keys():
            current_price = prices.get(index_name)
            if not current_price:
                continue
                
            # Analyze relevant news
            relevant_news = [n for n in news if self.is_relevant_to_index(n['headline'], index_name)]
            
            # Get global indicators impact
            global_impact = self.analyze_global_impact(prices, index_name)
            
            # Generate prediction
            signal, reason, confidence = self.generate_signal(
                index_name, current_price, relevant_news, global_impact
            )
            
            # Calculate enhanced price fields
            price_source = getattr(self, 'price_sources', {}).get(index_name, 'unknown')
            dip_buy = current_price * 0.995 if signal == "BUY" else None
            return_pct = f"+{((current_price - dip_buy) / dip_buy * 100):.1f}%" if dip_buy else None
            
            prediction = MarketPrediction(
                stock=index_name,
                signal=signal,
                reason=reason,
                horizon="Tomorrow",
                confidence=confidence,
                current_price=current_price,
                price_source=price_source,
                dip_buy=dip_buy,
                return_pct=return_pct
            )
            
            predictions.append(prediction)
        
        return predictions
    
    def generate_stock_predictions(self, prices: Dict, news: List[Dict], horizon: str) -> List[MarketPrediction]:
        """Generate stock predictions for different investment horizons."""
        predictions = []
        
        for stock_name, symbol in self.stocks.items():
            current_price = prices.get(stock_name)
            if not current_price:
                continue
            
            # Get sector-specific news
            sector = self.get_stock_sector(stock_name)
            relevant_news = [n for n in news if self.is_relevant_to_sector(n['headline'], sector)]
            
            # Analyze technical indicators
            technical_signal = self.analyze_technical_indicators(stock_name, current_price)
            
            # Generate prediction
            signal, reason, confidence = self.generate_stock_signal(
                stock_name, current_price, relevant_news, technical_signal, horizon
            )
            
            # Calculate price target
            price_target = self.calculate_price_target(current_price, signal, horizon)
            
            # Calculate enhanced price fields
            price_source = getattr(self, 'price_sources', {}).get(stock_name, 'unknown')
            dip_buy = current_price * 0.98 if signal == "BUY" else None
            
            if signal == "BUY" and price_target:
                return_pct = f"+{((price_target - current_price) / current_price * 100):.1f}%"
            elif signal == "SELL" and price_target:
                return_pct = f"{((price_target - current_price) / current_price * 100):.1f}%"
            else:
                return_pct = None
            
            prediction = MarketPrediction(
                stock=stock_name,
                signal=signal,
                reason=reason,
                horizon=horizon,
                confidence=confidence,
                current_price=current_price,
                price_target=price_target,
                price_source=price_source,
                dip_buy=dip_buy,
                return_pct=return_pct
            )
            
            predictions.append(prediction)
        
        # Sort by confidence and return top picks
        predictions.sort(key=lambda x: x.confidence, reverse=True)
        
        if horizon == "Intraday":
            return predictions[:10]  # Top 10 intraday picks
        elif horizon == "Short-term":
            return predictions[:15]  # Top 15 short-term picks
        else:
            return predictions[:20]  # Top 20 long-term picks
    
    def get_fallback_price(self, stock_name: str) -> None:
        """Retained for compatibility; fabricated prices are never returned."""
        logger.warning("DATA UNAVAILABLE for %s: no fallback prices are provided", stock_name)
        return None
    
    def is_relevant_to_index(self, headline: str, index: str) -> bool:
        """Check if news is relevant to a specific index."""
        headline_lower = headline.lower()
        
        index_keywords = {
            "NIFTY": ["nifty", "nse", "indian market", "market", "index", "nifty 50"],
            "SENSEX": ["sensex", "bse", "bombay", "sensex", "index"],
            "BANKNIFTY": ["bank", "banking", "finance", "rbi", "interest", "loan", "credit"]
        }
        
        keywords = index_keywords.get(index, [])
        return any(keyword in headline_lower for keyword in keywords)
    
    def is_relevant_to_sector(self, headline: str, sector: str) -> bool:
        """Check if news is relevant to a specific sector."""
        headline_lower = headline.lower()
        
        sector_keywords = {
            "Banking": ["bank", "banking", "finance", "rbi", "interest", "loan", "credit"],
            "IT": ["tech", "software", "it", "digital", "ai", "computer", "technology"],
            "Auto": ["auto", "car", "vehicle", "automobile", "motor", "tata motors"],
            "Energy": ["oil", "energy", "petrol", "diesel", "crude", "ongc", "bpcl"],
            "Metals": ["steel", "metal", "iron", "aluminum", "copper", "tata steel"],
            "Pharma": ["pharma", "medicine", "drug", "health", "hospital", "vaccine"],
            "Aviation": ["airline", "aviation", "flight", "indigo", "spicejet", "air"],
            "Gold": ["gold", "jewelry", "titan", "muthoot", "pcjeweller"]
        }
        
        keywords = sector_keywords.get(sector, [])
        return any(keyword in headline_lower for keyword in keywords)
    
    def get_stock_sector(self, stock_name: str) -> str:
        """Get the sector of a stock."""
        sector_mapping = {
            # Banking
            "HDFCBANK": "Banking", "ICICIBANK": "Banking", "KOTAKBANK": "Banking", 
            "SBIN": "Banking", "AXISBANK": "Banking",
            
            # IT
            "TCS": "IT", "INFY": "IT", "WIPRO": "IT", "TECHM": "IT", "HCLTECH": "IT",
            
            # Auto
            "TATAMOTORS": "Auto", "MARUTI": "Auto", "M&M": "Auto", 
            "HEROMOTOCO": "Auto", "BAJAJ-AUTO": "Auto",
            
            # Energy
            "ONGC": "Energy", "COALINDIA": "Energy", "BPCL": "Energy", 
            "IOC": "Energy", "RELIANCE": "Energy",
            
            # Metals
            "TATASTEEL": "Metals", "HINDALCO": "Metals", "JSWSTEEL": "Metals", "NMDC": "Metals",
            
            # Pharma
            "SUNPHARMA": "Pharma", "DRREDDY": "Pharma", "CIPLA": "Pharma", "LUPIN": "Pharma",
            
            # Aviation
            "INDIGO": "Aviation", "SPICEJET": "Aviation",
            
            # Gold
            "TITAN": "Gold", "PCJEWELLER": "Gold", "MUTHOOTFIN": "Gold"
        }
        
        return sector_mapping.get(stock_name, "General")
    
    def analyze_global_impact(self, prices: Dict, index: str) -> Dict[str, float]:
        """Analyze impact of global indicators on Indian indices."""
        impact = {}
        
        # Crude oil impact (negative for aviation, positive for oil companies)
        crude_price = prices.get("crude_oil")
        if crude_price:
            if index == "NIFTY" or index == "SENSEX":
                impact["crude_oil"] = -0.1 if crude_price > 80 else 0.1
            else:
                impact["crude_oil"] = 0.0
        
        # Gold impact (positive during uncertainty)
        gold_price = prices.get("gold")
        if gold_price:
            impact["gold"] = 0.15 if gold_price > 2000 else -0.05
        
        # USD-INR impact
        usd_inr = prices.get("usd_inr")
        if usd_inr:
            impact["usd_inr"] = -0.1 if usd_inr > 83 else 0.1
        
        # US markets impact
        snp_price = prices.get("snp500")
        if snp_price:
            impact["us_markets"] = 0.2  # Positive correlation
        
        return impact
    
    def analyze_technical_indicators(self, stock: str, current_price: float) -> Dict:
        """Return unavailable until timestamped candle history is integrated."""
        return {"signal": "UNAVAILABLE", "strength": 0.0}
    
    def generate_signal(self, stock: str, current_price: float, news: List[Dict], global_impact: Dict) -> tuple:
        """Generate trading signal with reasoning."""
        # Analyze news sentiment
        positive_news = sum(1 for n in news if n['impact'] > 0.6)
        negative_news = sum(1 for n in news if n['impact'] < 0.4)
        
        # Calculate overall sentiment score
        news_score = (positive_news - negative_news) / max(len(news), 1)
        
        # Calculate global impact score
        global_score = sum(global_impact.values()) / max(len(global_impact), 1)
        
        # Combined score
        total_score = news_score * 0.6 + global_score * 0.4
        
        # Generate signal and reason
        if total_score > 0.2:
            signal = "BUY"
            reason = self.generate_buy_reason(stock, news, global_impact)
            confidence = min(0.5 + total_score, 0.9)
        elif total_score < -0.2:
            signal = "SELL"
            reason = self.generate_sell_reason(stock, news, global_impact)
            confidence = min(0.5 + abs(total_score), 0.9)
        else:
            signal = "HOLD"
            reason = self.generate_hold_reason(stock, news, global_impact)
            confidence = 0.5
        
        return signal, reason, confidence
    
    def generate_stock_signal(self, stock: str, current_price: float, news: List[Dict], 
                            technical: Dict, horizon: str) -> tuple:
        """Generate stock-specific signal."""
        # Combine news, technical, and sector analysis
        news_score = sum(n['impact'] for n in news[:3]) / max(len(news[:3]), 1) if news else 0.5
        technical_score = technical['strength'] if technical['signal'] == "BUY" else -technical['strength'] if technical['signal'] == "SELL" else 0
        
        # Weight by horizon
        if horizon == "Intraday":
            total_score = news_score * 0.7 + technical_score * 0.3
        elif horizon == "Short-term":
            total_score = news_score * 0.6 + technical_score * 0.4
        else:  # Long-term
            total_score = news_score * 0.4 + technical_score * 0.6
        
        # Generate signal
        if total_score > 0.3:
            signal = "BUY"
            reason = self.generate_stock_buy_reason(stock, news, technical, horizon)
            confidence = min(0.6 + total_score, 0.95)
        elif total_score < -0.3:
            signal = "SELL"
            reason = self.generate_stock_sell_reason(stock, news, technical, horizon)
            confidence = min(0.6 + abs(total_score), 0.95)
        else:
            signal = "HOLD"
            reason = self.generate_stock_hold_reason(stock, news, technical, horizon)
            confidence = 0.5
        
        return signal, reason, confidence
    
    def generate_buy_reason(self, stock: str, news: List[Dict], global_impact: Dict) -> str:
        """Generate dynamic buy reason based on current news."""
        reasons = []
        
        # Check news
        for article in news[:3]:
            if "budget" in article['headline'].lower():
                reasons.append("Budget announcements positive for market")
            elif "rbi" in article['headline'].lower() and "rate cut" in article['headline'].lower():
                reasons.append("RBI rate cut expected to boost markets")
            elif "foreign investment" in article['headline'].lower():
                reasons.append("Foreign investment inflows supporting market")
            elif "earnings" in article['headline'].lower() and "beat" in article['headline'].lower():
                reasons.append("Strong earnings results driving market optimism")
        
        # Check global factors
        if global_impact.get("us_markets", 0) > 0.1:
            reasons.append("US markets strong - positive global sentiment")
        
        if global_impact.get("crude_oil", 0) < 0:
            reasons.append("Crude oil prices falling - reducing inflation pressure")
        
        # Default reason
        if not reasons:
            reasons.append("Market sentiment positive with supportive economic indicators")
        
        return " | ".join(reasons[:2])
    
    def generate_sell_reason(self, stock: str, news: List[Dict], global_impact: Dict) -> str:
        """Generate dynamic sell reason based on current news."""
        reasons = []
        
        # Check news
        for article in news[:3]:
            if "inflation" in article['headline'].lower() and "rising" in article['headline'].lower():
                reasons.append("Rising inflation concerns weighing on market")
            elif "rbi" in article['headline'].lower() and "rate hike" in article['headline'].lower():
                reasons.append("RBI rate hike concerns impacting market")
            elif "geopolitical" in article['headline'].lower() or "war" in article['headline'].lower():
                reasons.append("Geopolitical tensions creating market uncertainty")
            elif "foreign" in article['headline'].lower() and "outflow" in article['headline'].lower():
                reasons.append("Foreign investor outflows pressuring market")
        
        # Check global factors
        if global_impact.get("us_markets", 0) < -0.1:
            reasons.append("US markets weak - negative global sentiment")
        
        if global_impact.get("crude_oil", 0) > 0.1:
            reasons.append("Crude oil prices rising - inflation concerns")
        
        # Default reason
        if not reasons:
            reasons.append("Market sentiment negative with economic headwinds")
        
        return " | ".join(reasons[:2])
    
    def generate_hold_reason(self, stock: str, news: List[Dict], global_impact: Dict) -> str:
        """Generate dynamic hold reason based on current news."""
        reasons = []
        
        # Check for mixed signals
        positive_count = sum(1 for n in news if n['impact'] > 0.6)
        negative_count = sum(1 for n in news if n['impact'] < 0.4)
        
        if positive_count == negative_count:
            reasons.append("Mixed market signals - wait for clear direction")
        else:
            reasons.append("Market uncertainty - better to wait and watch")
        
        # Add specific context
        if any("election" in n['headline'].lower() for n in news):
            reasons.append("Election outcome uncertainty - hold positions")
        
        if not reasons:
            reasons.append("Neutral market conditions - maintain current positions")
        
        return " | ".join(reasons[:2])
    
    def generate_stock_buy_reason(self, stock: str, news: List[Dict], technical: Dict, horizon: str) -> str:
        """Generate stock-specific buy reasons."""
        sector = self.get_stock_sector(stock)
        reasons = []
        
        # Sector-specific reasons
        for article in news[:3]:
            headline_lower = article['headline'].lower()
            
            if sector == "Banking" and "loan" in headline_lower and "growth" in headline_lower:
                reasons.append("Loan growth accelerating - banking sector positive")
            elif sector == "IT" and ("digital" in headline_lower or "tech" in headline_lower):
                reasons.append("Digital transformation driving IT sector growth")
            elif sector == "Auto" and ("sales" in headline_lower and "rise" in headline_lower):
                reasons.append("Auto sales rising - sector momentum strong")
            elif sector == "Energy" and ("oil" in headline_lower and "demand" in headline_lower):
                reasons.append("Oil demand increasing - energy stocks benefit")
            elif sector == "Aviation" and ("travel" in headline_lower and "recovery" in headline_lower):
                reasons.append("Travel recovery boosting aviation sector")
            elif sector == "Gold" and ("gold" in headline_lower and "safe" in headline_lower):
                reasons.append("Gold as safe haven demand rising")
        
        # Technical reasons
        if technical['signal'] == "BUY":
            reasons.append("Strong technical indicators with upward momentum")
        
        # Horizon-specific reasons
        if horizon == "Intraday":
            reasons.append("Positive intraday momentum with volume support")
        elif horizon == "Short-term":
            reasons.append("Short-term catalysts identified for upside potential")
        else:
            reasons.append("Strong fundamentals for long-term growth")
        
        return " | ".join(reasons[:2]) if reasons else f"Positive outlook for {stock} based on current market conditions"
    
    def generate_stock_sell_reason(self, stock: str, news: List[Dict], technical: Dict, horizon: str) -> str:
        """Generate stock-specific sell reasons."""
        sector = self.get_stock_sector(stock)
        reasons = []
        
        # Sector-specific reasons
        for article in news[:3]:
            headline_lower = article['headline'].lower()
            
            if sector == "Banking" and "npa" in headline_lower:
                reasons.append("NPA concerns rising - banking sector pressure")
            elif sector == "IT" and ("slowdown" in headline_lower or "layoff" in headline_lower):
                reasons.append("IT slowdown concerns - sector under pressure")
            elif sector == "Auto" and ("sales" in headline_lower and "decline" in headline_lower):
                reasons.append("Auto sales declining - sector weakness")
            elif sector == "Energy" and ("oil" in headline_lower and "fall" in headline_lower):
                reasons.append("Oil prices falling - energy stocks pressured")
            elif sector == "Aviation" and ("fuel" in headline_lower and "rise" in headline_lower):
                reasons.append("Fuel costs rising - aviation margins squeezed")
        
        # Technical reasons
        if technical['signal'] == "SELL":
            reasons.append("Technical indicators showing bearish momentum")
        
        # Horizon-specific reasons
        if horizon == "Intraday":
            reasons.append("Intraday weakness with selling pressure")
        elif horizon == "Short-term":
            reasons.append("Short-term headwinds expected for sector")
        else:
            reasons.append("Long-term fundamentals deteriorating")
        
        return " | ".join(reasons[:2]) if reasons else f"Negative outlook for {stock} based on current market conditions"
    
    def generate_stock_hold_reason(self, stock: str, news: List[Dict], technical: Dict, horizon: str) -> str:
        """Generate stock-specific hold reasons."""
        reasons = []
        
        # Mixed signals
        if technical['signal'] == "HOLD":
            reasons.append("Technical indicators neutral - waiting for clear signal")
        
        # News-based
        positive_news = sum(1 for n in news if n['impact'] > 0.6)
        negative_news = sum(1 for n in news if n['impact'] < 0.4)
        
        if positive_news == negative_news:
            reasons.append("Mixed news flow - better to wait for clarity")
        
        # Sector uncertainty
        if any("uncertain" in n['headline'].lower() for n in news):
            reasons.append("Sector uncertainty - maintain current position")
        
        return " | ".join(reasons[:2]) if reasons else f"Neutral outlook for {stock} - wait for clear signals"
    
    def calculate_price_target(self, current_price: float, signal: str, horizon: str) -> Optional[float]:
        """Calculate price target based on signal and horizon."""
        if signal == "HOLD":
            return current_price
        
        # Calculate percentage change based on horizon
        if horizon == "Intraday":
            change_pct = 0.02 if signal == "BUY" else -0.02  # 2% intraday
        elif horizon == "Short-term":
            change_pct = 0.05 if signal == "BUY" else -0.05  # 5% short-term
        else:
            change_pct = 0.15 if signal == "BUY" else -0.15  # 15% long-term
        
        return current_price * (1 + change_pct)
    
    def save_predictions_to_json(self, predictions: Dict, filename: str = None):
        """Save predictions to JSON file."""
        if filename is None:
            filename = f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.data_dir / filename
        
        # Convert MarketPrediction objects to dictionaries with enhanced fields
        json_data = {}
        for category, preds in predictions.items():
            json_data[category] = [
                {
                    "stock": pred.stock,
                    "signal": pred.signal,
                    "reason": pred.reason,
                    "horizon": pred.horizon,
                    "confidence": pred.confidence,
                    "current_price": f"₹{pred.current_price:.2f}" if pred.current_price else "N/A",
                    "dip_buy": f"₹{pred.dip_buy:.2f}" if pred.dip_buy else "N/A",
                    "target": f"₹{pred.price_target:.2f} ({pred.return_pct})" if pred.price_target and pred.return_pct else "N/A",
                    "price_target": pred.price_target,
                    "source": pred.price_source if pred.price_source else "unknown",
                    "timestamp": datetime.now().isoformat()
                }
                for pred in preds
            ]
        
        with open(filepath, 'w') as f:
            json.dump(json_data, f, indent=2)
        
        logger.info(f"Predictions saved to {filepath}")
        return filepath
    
    def run_analysis_cycle(self):
        """Run complete analysis cycle."""
        logger.info("Starting market analysis cycle...")
        
        try:
            # Fetch real-time data
            prices = self.fetch_real_time_prices()
            logger.info(f"Fetched prices for {len(prices)} assets")
            if not prices:
                self.predictions_cache = {
                    "intraday": [],
                    "short_term": [],
                    "long_term": [],
                    "indices": [],
                }
                self.news_cache = []
                logger.warning("Analysis skipped: verified provider data is unavailable")
                return
            
            # Fetch latest news
            news = self.fetch_latest_news()
            logger.info(f"Fetched {len(news)} news articles")
            
            # Generate predictions
            index_predictions = self.generate_index_predictions(prices, news)
            intraday_predictions = self.generate_stock_predictions(prices, news, "Intraday")
            short_term_predictions = self.generate_stock_predictions(prices, news, "Short-term")
            long_term_predictions = self.generate_stock_predictions(prices, news, "Long-term")
            
            # Cache predictions
            self.predictions_cache = {
                "indices": index_predictions,
                "intraday": intraday_predictions,
                "short_term": short_term_predictions,
                "long_term": long_term_predictions
            }
            
            # Save to JSON
            self.save_predictions_to_json(self.predictions_cache)
            
            logger.info("Analysis cycle completed successfully")
            
        except Exception as e:
            logger.error(f"Error in analysis cycle: {e}")
    
    def start_continuous_analysis(self):
        """Background collection is delegated to the scheduled Worker."""
        logger.warning("Continuous local analysis is disabled; use the scheduled Worker.")
    
    def get_predictions_json(self) -> str:
        """Get current predictions as JSON string with enhanced format."""
        return json.dumps({
            category: [
                {
                    "stock": pred.stock,
                    "signal": pred.signal,
                    "reason": pred.reason,
                    "horizon": pred.horizon,
                    "confidence": pred.confidence,
                    "current_price": f"₹{pred.current_price:.2f}" if pred.current_price else "N/A",
                    "dip_buy": f"₹{pred.dip_buy:.2f}" if pred.dip_buy else "N/A",
                    "target": f"₹{pred.price_target:.2f} ({pred.return_pct})" if pred.price_target and pred.return_pct else "N/A",
                    "price_target": pred.price_target,
                    "source": pred.price_source if pred.price_source else "unknown"
                }
                for pred in preds
            ]
            for category, preds in self.predictions_cache.items()
        }, indent=2)

# Main execution
if __name__ == "__main__":
    analyzer = AdvancedMarketAnalyzer()
    
    # Run initial analysis
    analyzer.run_analysis_cycle()
    
    # Print sample predictions
    print("\n=== MARKET PREDICTIONS ===")
    print(analyzer.get_predictions_json())
    
    # Start continuous analysis (comment out for testing)
    # analyzer.start_continuous_analysis()
