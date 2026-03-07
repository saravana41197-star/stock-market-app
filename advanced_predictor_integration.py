"""Integration of Advanced Market Analyzer with Streamlit UI."""
import streamlit as st
import json
import pandas as pd
from datetime import datetime
import time
from advanced_market_analyzer import AdvancedMarketAnalyzer, MarketPrediction
import threading
import schedule

class AdvancedPredictorIntegration:
    def __init__(self):
        self.analyzer = AdvancedMarketAnalyzer()
        self.last_update = None
        self.prediction_cache = {}
        
        # Initialize session state
        if 'advanced_predictions' not in st.session_state:
            st.session_state.advanced_predictions = {}
        if 'last_advanced_update' not in st.session_state:
            st.session_state.last_advanced_update = None
    
    def run_background_analysis(self):
        """Run analysis in background thread."""
        def analysis_thread():
            while True:
                try:
                    self.analyzer.run_analysis_cycle()
                    st.session_state.advanced_predictions = self.analyzer.predictions_cache
                    st.session_state.last_advanced_update = datetime.now()
                    time.sleep(60)  # Update every minute
                except Exception as e:
                    st.error(f"Background analysis error: {e}")
                    time.sleep(60)
        
        thread = threading.Thread(target=analysis_thread, daemon=True)
        thread.start()
    
    def get_current_predictions(self) -> dict:
        """Get current predictions with fallback."""
        # Check if we have recent predictions
        if (st.session_state.advanced_predictions and 
            st.session_state.last_advanced_update and
            (datetime.now() - st.session_state.last_advanced_update).seconds < 300):  # 5 minutes old
            return st.session_state.advanced_predictions
        
        # Run fresh analysis
        try:
            with st.spinner("🔄 Analyzing market data..."):
                self.analyzer.run_analysis_cycle()
                st.session_state.advanced_predictions = self.analyzer.predictions_cache
                st.session_state.last_advanced_update = datetime.now()
                return st.session_state.advanced_predictions
        except Exception as e:
            st.error(f"Error generating predictions: {e}")
            return {}
    
    def display_index_predictions(self, predictions: dict):
        """Display index predictions in cards."""
        st.subheader("📈 Tomorrow's Market Predictions")
        
        index_preds = predictions.get('indices', [])
        
        if not index_preds:
            st.warning("No index predictions available")
            return
        
        # Create columns for each index
        cols = st.columns(len(index_preds))
        
        for i, pred in enumerate(index_preds):
            with cols[i]:
                # Card styling based on signal
                if pred.signal == "BUY":
                    bg_color = "linear-gradient(135deg, #28a745 0%, #20c997 100%)"
                    emoji = "📈"
                elif pred.signal == "SELL":
                    bg_color = "linear-gradient(135deg, #dc3545 0%, #fd7e14 100%)"
                    emoji = "📉"
                else:
                    bg_color = "linear-gradient(135deg, #6c757d 0%, #495057 100%)"
                    emoji = "➡️"
                
                st.markdown(f"""
                <div style="background: {bg_color}; color: white; padding: 20px; border-radius: 15px; margin: 10px 0; text-align: center;">
                    <h3>{emoji} {pred.stock}</h3>
                    <h2>{pred.signal}</h2>
                    <p><strong>Current:</strong> ₹{pred.current_price:.2f}</p>
                    <p><strong>Confidence:</strong> {pred.confidence:.1%}</p>
                    <p><strong>Reason:</strong></p>
                    <p style="font-size: 0.9em;">{pred.reason}</p>
                </div>
                """, unsafe_allow_html=True)
    
    def display_stock_predictions_table(self, predictions: list, title: str, horizon: str):
        """Display stock predictions in a detailed table."""
        st.subheader(f"📊 {title}")
        
        if not predictions:
            st.warning(f"No {horizon.lower()} predictions available")
            return
        
        # Create DataFrame
        data = []
        for pred in predictions:
            data.append({
                "Stock": pred.stock,
                "Signal": pred.signal,
                "Current Price": f"₹{pred.current_price:.2f}" if pred.current_price else "N/A",
                "Target Price": f"₹{pred.price_target:.2f}" if pred.price_target else "N/A",
                "Potential Return": f"{((pred.price_target - pred.current_price) / pred.current_price * 100):+.1f}%" if pred.current_price and pred.price_target else "N/A",
                "Confidence": f"{pred.confidence:.1%}",
                "Reason": pred.reason
            })
        
        df = pd.DataFrame(data)
        
        # Add color coding for signals
        def color_signal(val):
            if val == "BUY":
                return "background-color: #d4edda; color: #155724"
            elif val == "SELL":
                return "background-color: #f8d7da; color: #721c24"
            else:
                return "background-color: #fff3cd; color: #856404"
        
        # Add color coding for returns
        def color_return(val):
            if isinstance(val, str) and val.startswith('+'):
                return "color: #28a745; font-weight: bold"
            elif isinstance(val, str) and val.startswith('-'):
                return "color: #dc3545; font-weight: bold"
            return ""
        
        # Apply styling
        styled_df = df.style.applymap(color_signal, subset=['Signal'])\
                           .applymap(color_return, subset=['Potential Return'])\
                           .set_properties(**{'text-align': 'center'})
        
        st.dataframe(styled_df, use_container_width=True)
        
        # Show summary stats
        buys = len([p for p in predictions if p.signal == "BUY"])
        sells = len([p for p in predictions if p.signal == "SELL"])
        holds = len([p for p in predictions if p.signal == "HOLD"])
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📈 BUY Signals", buys)
        with col2:
            st.metric("📉 SELL Signals", sells)
        with col3:
            st.metric("➡️ HOLD Signals", holds)
        with col4:
            st.metric("📊 Total Predictions", len(predictions))
    
    def display_news_feed(self, news: list):
        """Display latest news feed."""
        st.subheader("📰 Latest Market News")
        
        if not news:
            st.warning("No news available")
            return
        
        # Display top 10 news items
        for article in news[:10]:
            impact_color = "#28a745" if article['impact'] > 0.6 else "#dc3545" if article['impact'] < 0.4 else "#ffc107"
            
            st.markdown(f"""
            <div style="border-left: 4px solid {impact_color}; padding: 10px; margin: 10px 0; background-color: #f8f9fa;">
                <p><strong>{article['source']}</strong> - {article['timestamp'].strftime('%H:%M')}</p>
                <p>{article['headline']}</p>
                <p><small>Impact Score: {article['impact']:.2f}</small></p>
            </div>
            """, unsafe_allow_html=True)
    
    def display_advanced_dashboard(self):
        """Display the complete advanced dashboard."""
        st.title("🚀 Advanced Indian Market Analyzer")
        st.markdown("---")
        
        # Get current predictions
        predictions = self.get_current_predictions()
        
        if not predictions:
            st.error("Unable to load predictions. Please try again.")
            return
        
        # Display last update time
        if st.session_state.last_advanced_update:
            st.info(f"🕒 Last Updated: {st.session_state.last_advanced_update.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Index Predictions
        self.display_index_predictions(predictions)
        
        st.markdown("---")
        
        # Stock Predictions by Horizon
        col1, col2, col3 = st.columns(3)
        
        with col1:
            self.display_stock_predictions_table(
                predictions.get('intraday', []), 
                "Intraday Picks (Today)", 
                "Intraday"
            )
        
        with col2:
            self.display_stock_predictions_table(
                predictions.get('short_term', []), 
                "Short-term Picks (Weeks)", 
                "Short-term"
            )
        
        with col3:
            self.display_stock_predictions_table(
                predictions.get('long_term', []), 
                "Long-term Picks (6+ Months)", 
                "Long-term"
            )
        
        st.markdown("---")
        
        # News Feed
        self.display_news_feed(self.analyzer.news_cache)
        
        # Export functionality
        st.markdown("---")
        st.subheader("📤 Export Predictions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Download JSON"):
                json_data = self.analyzer.get_predictions_json()
                st.download_button(
                    label="Download Predictions JSON",
                    data=json_data,
                    file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        
        with col2:
            if st.button("🔄 Force Refresh"):
                st.session_state.advanced_predictions = {}
                st.session_state.last_advanced_update = None
                st.rerun()
        
        # Performance disclaimer
        st.markdown("---")
        st.warning("""
        ⚠️ **Performance Disclaimer**: 
        These predictions are based on AI analysis of market data and news. 
        They are for educational purposes only and NOT financial advice. 
        Always consult with qualified financial advisors before making investment decisions.
        Markets are inherently risky and predictions can be wrong.
        """)

# Streamlit page integration
def show_advanced_market_page():
    """Show the advanced market analyzer page."""
    integration = AdvancedPredictorIntegration()
    
    # Start background analysis
    if 'background_analysis_started' not in st.session_state:
        integration.run_background_analysis()
        st.session_state.background_analysis_started = True
    
    # Display dashboard
    integration.display_advanced_dashboard()

# Example usage in main app
if __name__ == "__main__":
    show_advanced_market_page()
