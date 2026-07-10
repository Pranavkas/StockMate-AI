import json
import time

import pandas as pd
import requests
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="StockMate AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API URL (change if deployed)
API_URL = "http://localhost:8000"

# Custom CSS for premium styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    /* Global Typography & Background Override */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* App Header Design */
    .app-header {
        display: flex;
        align-items: center;
        gap: 20px;
        padding: 24px;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.08) 0%, rgba(168, 85, 247, 0.04) 100%);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 20px;
        margin-bottom: 30px;
        backdrop-filter: blur(10px);
    }
    .header-logo {
        font-size: 3rem;
        animation: float 4s ease-in-out infinite;
    }
    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-8px); }
    }
    .header-text-container {
        display: flex;
        flex-direction: column;
    }
    .header-title {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.03em;
    }
    .header-subtitle {
        color: #94a3b8;
        font-size: 0.95rem;
        margin: 4px 0 0 0;
    }

    /* Custom Metric Cards */
    .custom-metric-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.45) 0%, rgba(15, 23, 42, 0.6) 100%);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
        position: relative;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(12px);
    }
    .custom-metric-card:hover {
        transform: translateY(-4px);
        border-color: rgba(99, 102, 241, 0.35);
        box-shadow: 0 15px 30px rgba(99, 102, 241, 0.12);
    }
    .custom-metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: linear-gradient(to bottom, #6366f1, #a855f7);
    }
    .metric-icon {
        font-size: 1.5rem;
        position: absolute;
        top: 15px;
        right: 15px;
        opacity: 0.8;
    }
    .metric-title {
        color: #94a3b8;
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .metric-value {
        color: #f8fafc;
        font-size: 1.6rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    /* Live Stock Price Checker Card */
    .stock-price-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(99, 102, 241, 0.05) 100%);
        border: 1px solid rgba(16, 185, 129, 0.25);
        border-radius: 16px;
        padding: 24px;
        margin: 20px 0;
        text-align: center;
        box-shadow: 0 8px 32px rgba(16, 185, 129, 0.08);
        backdrop-filter: blur(8px);
        animation: scaleIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    @keyframes scaleIn {
        from { transform: scale(0.95); opacity: 0; }
        to { transform: scale(1); opacity: 1; }
    }
    .stock-symbol-badge {
        display: inline-block;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 6px 16px;
        font-size: 1rem;
        font-weight: 800;
        border-radius: 30px;
        margin-bottom: 12px;
        letter-spacing: 0.05em;
        box-shadow: 0 4px 10px rgba(16, 185, 129, 0.3);
    }
    .stock-price-label {
        color: #94a3b8;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .stock-price-value {
        color: #f8fafc;
        font-size: 2.4rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    /* Premium Buttons */
    div.stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: white !important;
        border: none !important;
        padding: 10px 20px !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        transition: all 0.2s ease-in-out !important;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2) !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 18px rgba(99, 102, 241, 0.35) !important;
        background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%) !important;
    }
    div.stButton > button:active {
        transform: translateY(0) !important;
    }

    /* Sidebar Button styling */
    [data-testid="stSidebar"] div.stButton > button {
        background: rgba(255, 255, 255, 0.04) !important;
        color: #cbd5e1 !important;
        border: 1px solid rgba(255, 255, 255, 0.07) !important;
        box-shadow: none !important;
        font-size: 0.9rem !important;
    }
    [data-testid="stSidebar"] div.stButton > button:hover {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.12) 0%, rgba(168, 85, 247, 0.06) 100%) !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
        color: white !important;
    }

    /* Chat Bubbles Style */
    .chat-message {
        padding: 16px 20px;
        border-radius: 16px;
        margin-bottom: 16px;
        font-size: 0.95rem;
        line-height: 1.5;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        max-width: 80%;
        animation: fadeIn 0.35s ease-out;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .user-message {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 4px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: left;
    }
    .bot-message {
        background: rgba(30, 41, 59, 0.65);
        color: #f1f5f9;
        margin-right: auto;
        border-bottom-left-radius: 4px;
        border: 1px solid rgba(255, 255, 255, 0.07);
        backdrop-filter: blur(8px);
        text-align: left;
    }

    /* Form Inputs */
    .stTextInput input, .stNumberInput input, .stSelectbox [data-baseweb="select"] {
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        background-color: rgba(15, 23, 42, 0.4) !important;
        color: #f8fafc !important;
        padding: 10px 14px !important;
        transition: all 0.25s !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "page" not in st.session_state:
    st.session_state.page = "chat"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()
if "add_success" not in st.session_state:
    st.session_state.add_success = None
if "stock_input" not in st.session_state:
    st.session_state.stock_input = ""
if "search_result" not in st.session_state:
    st.session_state.search_result = None

# Sidebar
with st.sidebar:
    st.title("🤖 StockMate AI")
    st.markdown("---")
    
    # User selection
    user_id = st.number_input("User ID", min_value=1, value=1, step=1, key="sidebar_user_id")
    
    st.markdown("---")
    st.markdown("### Features")
    st.markdown("✅ Real-time stock prices")
    st.markdown("✅ Portfolio tracking")
    st.markdown("✅ AI-powered chat")
    st.markdown("✅ Profit/Loss calculation")
    
    st.markdown("---")
    st.markdown("### Navigation")
    if st.button("💬 Chat Assistant", use_container_width=True):
        st.session_state.page = "chat"
        st.rerun()
    if st.button("📊 Portfolio Dashboard", use_container_width=True):
        st.session_state.page = "portfolio"
        st.rerun()
    if st.button("🔍 Stock Price Checker", use_container_width=True):
        st.session_state.page = "stocks"
        st.rerun()
    
    st.markdown("---")
    st.markdown(f"**Server Status:**")
    try:
        response = requests.get(f"{API_URL}/health", timeout=3)
        if response.status_code == 200:
            st.success("🟢 Connected")
        else:
            st.error("🔴 Server Error")
    except:
        st.error("🔴 Server Offline")
    
    if st.button("🔄 Refresh All Data", use_container_width=True):
        st.session_state.last_refresh = time.time()
        st.rerun()

# Main content
st.markdown("""
<div class="app-header">
    <div class="header-logo">🤖</div>
    <div class="header-text-container">
        <h1 class="header-title">StockMate AI</h1>
        <p class="header-subtitle">Your Intelligent Portfolio & Wealth Companion</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ============================================
# PAGE 1: CHAT ASSISTANT
# ============================================
if st.session_state.page == "chat":
    st.header("💬 AI Chat Assistant")
    st.caption("Ask about your portfolio, stocks, or investing advice")
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f"<div class='chat-message user-message'>🧑 **You:** {message['content']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='chat-message bot-message'>🤖 **StockMate AI:** {message['content']}</div>", unsafe_allow_html=True)
    
    # Chat input
    with st.container():
        col1, col2 = st.columns([6, 1])
        with col1:
            user_input = st.text_input("Ask me anything:", key="chat_input", placeholder="e.g., How is my portfolio performing?", label_visibility="collapsed")
        with col2:
            send_button = st.button("Send 📤", use_container_width=True)
    
    if send_button and user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        with st.spinner("🤔 Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat/stream",
                    json={"message": user_input, "user_id": user_id},
                    timeout=30,
                    stream=True
                )
                
                if response.status_code == 200:
                    full_response = ""
                    response_placeholder = st.empty()
                    
                    for line in response.iter_lines():
                        if line:
                            line = line.decode('utf-8')
                            if line.startswith('data: '):
                                try:
                                    data = json.loads(line[6:])
                                    if 'content' in data:
                                        full_response += data['content']
                                        response_placeholder.markdown(f"<div class='chat-message bot-message'>🤖 **StockMate-AI:** {full_response}▌</div>", unsafe_allow_html=True)
                                    elif data.get('done'):
                                        response_placeholder.markdown(f"<div class='chat-message bot-message'>🤖 **StockMate-AI:** {full_response}</div>", unsafe_allow_html=True)
                                        break
                                except json.JSONDecodeError:
                                    pass
                    
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                else:
                    st.error(f"Error: {response.status_code}")
                    
            except Exception as e:
                st.error(f"Connection error: {str(e)}")
                st.info("Make sure FastAPI server is running on port 8000")
        
        st.rerun()
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# ============================================
# PAGE 2: PORTFOLIO DASHBOARD (FIXED)
# ============================================
elif st.session_state.page == "portfolio":
    st.header("📊 Your Portfolio Dashboard")
    
    # Auto-refresh option
    col1, col2 = st.columns([3, 1])
    with col1:
        auto_refresh = st.checkbox("🔄 Auto-refresh every 10 seconds", value=False)
    with col2:
        if st.button("🔄 Refresh Now", use_container_width=True):
            st.session_state.last_refresh = time.time()
            st.rerun()
    
    # Auto-refresh logic
    if auto_refresh:
        if time.time() - st.session_state.last_refresh > 10:
            st.session_state.last_refresh = time.time()
            st.rerun()
        st.caption(f"Next refresh in {max(0, int(10 - (time.time() - st.session_state.last_refresh)))} seconds")
    
    # Show success message if stock was added
    if st.session_state.add_success:
        st.success(f"✅ {st.session_state.add_success}")
        st.session_state.add_success = None
    
    try:
        with st.spinner("Loading portfolio data..."):
            response = requests.get(f"{API_URL}/portfolio/{user_id}", timeout=15)
        
        if response.status_code == 200:
            portfolio = response.json()
            
            # Summary metrics
            summary = portfolio.get('summary', {})
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="custom-metric-card">
                    <div class="metric-icon">💰</div>
                    <div class="metric-title">Total Invested</div>
                    <div class="metric-value">₹{summary.get('total_invested', 0):,.2f}</div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="custom-metric-card">
                    <div class="metric-icon">📈</div>
                    <div class="metric-title">Current Value</div>
                    <div class="metric-value">₹{summary.get('total_current_value', 0):,.2f}</div>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                return_val = summary.get('total_return', 0)
                return_pct = summary.get('total_return_percent', 0)
                is_positive = return_val >= 0
                color = "#10b981" if is_positive else "#ef4444"
                arrow = "▲" if is_positive else "▼"
                st.markdown(f"""
                <div class="custom-metric-card">
                    <div class="metric-icon">📊</div>
                    <div class="metric-title">Total P&L</div>
                    <div class="metric-value" style="color: {color};">₹{return_val:,.2f}</div>
                    <div style="color: {color}; font-size: 0.9rem; font-weight: 600; margin-top: 4px; display: flex; align-items: center; gap: 4px;">
                        <span>{arrow}</span>
                        <span>{return_pct:.2f}%</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with col4:
                st.markdown(f"""
                <div class="custom-metric-card">
                    <div class="metric-icon">🏷️</div>
                    <div class="metric-title">Total Holdings</div>
                    <div class="metric-value">{portfolio.get('total_holdings', 0)}</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Holdings table
            st.subheader("📋 Your Holdings")
            holdings = portfolio.get('holdings', [])
            
            if holdings:
                # Create dataframe
                df = pd.DataFrame(holdings)
                
                # Select and rename columns
                display_df = df[[
                    'symbol', 'shares', 'buy_price', 'current_price', 
                    'invested', 'current_value', 'profit_loss', 'profit_loss_percent'
                ]].copy()
                
                display_df.columns = [
                    'Symbol', 'Shares', 'Buy Price (₹)', 'Current Price (₹)',
                    'Invested (₹)', 'Current Value (₹)', 'P&L (₹)', 'P&L (%)'
                ]
                
                # Color format for P&L
                def color_pnl(val):
                    if isinstance(val, (int, float)):
                        if val > 0:
                            return 'color: green'
                        elif val < 0:
                            return 'color: red'
                    return ''
                
                styled_df = display_df.style.applymap(color_pnl, subset=['P&L (₹)', 'P&L (%)'])
                st.dataframe(styled_df, use_container_width=True)
                
                # Performance chart
                st.subheader("📈 Performance by Stock")
                chart_data = pd.DataFrame({
                    'Stock': df['symbol'],
                    'P&L (₹)': df['profit_loss']
                })
                st.bar_chart(chart_data.set_index('Stock'))
                
                # Total invested vs current chart
                st.subheader("💰 Investment vs Current Value")
                comparison_data = pd.DataFrame({
                    'Category': ['Total Invested', 'Current Value'],
                    'Amount (₹)': [summary.get('total_invested', 0), summary.get('total_current_value', 0)]
                })
                st.bar_chart(comparison_data.set_index('Category'))
                
            else:
                st.info("📭 No holdings found. Go to 'Stock Price Checker' to add stocks to your portfolio!")
                
        else:
            st.error(f"Failed to fetch portfolio (Status: {response.status_code})")
            
    except requests.exceptions.Timeout:
        st.error("⏰ Connection timeout. Make sure FastAPI server is running.")
    except requests.exceptions.ConnectionError:
        st.error("🔌 Cannot connect to server. Please start FastAPI with: uvicorn src.main:app --reload --port 8000")
    except Exception as e:
        st.error(f"Error: {str(e)}")

# ============================================
# PAGE 3: STOCK PRICE CHECKER (WITH ADD TO PORTFOLIO)
# ============================================
elif st.session_state.page == "stocks":
    st.header("🔍 Real-time Stock Price Checker")
    st.caption("Search for any stock and add it to your portfolio")
    
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        stock_symbol = st.text_input("Enter stock symbol:", placeholder="Ola, TATASTEEL, RELIANCE, ITC", key="stock_input").upper().strip()
    with col2:
        check_price = st.button("🔍 Get Price", use_container_width=True)
    with col3:
        if st.button("🔄 Clear", use_container_width=True):
            st.session_state.stock_input = ""
            st.session_state.search_result = None
            st.rerun()
            
    if check_price and stock_symbol:
        with st.spinner(f"Fetching price for {stock_symbol}..."):
            try:
                response = requests.get(f"{API_URL}/price/{stock_symbol}", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    price = data.get('current_price', 0)
                    if price and price > 0:
                        st.session_state.search_result = {"symbol": stock_symbol, "price": price}
                        st.rerun()
                    else:
                        st.error(f"❌ Could not fetch price for {stock_symbol}. Please check the symbol and try again.")
                        st.session_state.search_result = None
                else:
                    st.error(f"❌ Could not fetch price for {stock_symbol}. Status: {response.status_code}")
                    st.session_state.search_result = None
            except requests.exceptions.Timeout:
                st.error("⏰ Request timeout. Please try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    # Display persistent search result and add form
    if st.session_state.search_result:
        search_symbol = st.session_state.search_result["symbol"]
        search_price = st.session_state.search_result["price"]
        
        st.markdown(f"""
        <div class="stock-price-card">
            <div class="stock-symbol-badge">{search_symbol}</div>
            <div class="stock-price-label">Current Live Price</div>
            <div class="stock-price-value">₹{search_price:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Add to portfolio section
        st.markdown("---")
        st.subheader(f"➕ Add {search_symbol} to Portfolio")
        
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            shares = st.number_input("Number of shares:", min_value=1, value=1, step=1, key="add_shares")
        with col2:
            buy_price = st.number_input("Buy price (₹):", min_value=1.0, value=float(search_price), step=10.0, key="add_price")
        with col3:
            st.write("")
            st.write("")
            add_button = st.button(f"➕ Add to Portfolio", use_container_width=True)
        
        if add_button:
            with st.spinner(f"Adding {shares} shares of {search_symbol}..."):
                try:
                    add_response = requests.post(
                        f"{API_URL}/portfolio/{user_id}/holdings",
                        json={"symbol": search_symbol, "shares": shares, "buy_price": buy_price},
                        timeout=10
                    )
                    
                    if add_response.status_code == 200:
                        result = add_response.json()
                        if "error" in result:
                            st.error(f"❌ {result['error']}")
                        else:
                            st.session_state.add_success = f"Added {shares} shares of {search_symbol} at ₹{buy_price}"
                            st.success(f"✅ {result.get('message', 'Stock added successfully!')}")
                            st.info("🔄 Redirecting to portfolio dashboard...")
                            st.session_state.search_result = None  # Clear state on success
                            time.sleep(1.5)
                            st.session_state.page = "portfolio"
                            st.rerun()
                    else:
                        st.error(f"Failed to add stock. Status: {add_response.status_code}")
                except Exception as e:
                    st.error(f"Error adding stock: {str(e)}")
                    
    # Popular stocks section
    st.markdown("---")
    st.subheader("📌 Popular Stocks (Click to instantly check & add)")
    
    popular_stocks = ["Suzlon", "PNB", "Adani Power", "LT", "RELIANCE", "TCS", "TATASTEEL", "HDFCBANK", "INFY", "SBIN", "WIPRO", "ITC"]
    
    # Create 4 columns for buttons
    cols = st.columns(4)
    for i, stock in enumerate(popular_stocks):
        with cols[i % 4]:
            if st.button(f"🔍 {stock}", key=f"pop_{stock}"):
                st.session_state.stock_input = stock
                # Instantly query the price
                with st.spinner(f"Fetching price for {stock}..."):
                    try:
                        response = requests.get(f"{API_URL}/price/{stock}", timeout=10)
                        if response.status_code == 200:
                            data = response.json()
                            price = data.get('current_price', 0)
                            if price and price > 0:
                                st.session_state.search_result = {"symbol": stock.upper(), "price": price}
                                st.rerun()
                            else:
                                st.error(f"❌ Could not fetch price for {stock}.")
                        else:
                            st.error(f"❌ Could not fetch price for {stock}. Status: {response.status_code}")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray; font-size: 12px;'>"
    "🤖 StockMate-AI Portfolio Assistant | Built with FastAPI, Gemini AI, and Streamlit<br>"
    "ℹ️ Portfolio auto-refreshes when enabled | Stock prices from Yahoo Finance"
    "</div>",
    unsafe_allow_html=True
)