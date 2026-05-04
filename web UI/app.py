import streamlit as st
import requests
import json
import time
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Valura AI Portfolio Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API URL (change if deployed)
API_URL = "http://localhost:8000"

# Custom CSS for better styling
st.markdown("""
<style>
    .stTextInput > div > div > input {
        font-size: 16px;
    }
    .chat-message {
        padding: 10px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .user-message {
        background-color: #e3f2fd;
        text-align: right;
    }
    .bot-message {
        background-color: #f5f5f5;
        text-align: left;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
    .stButton > button {
        width: 100%;
    }
    .success-toast {
        background-color: #d4edda;
        color: #155724;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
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

# Sidebar
with st.sidebar:
    st.title("🤖 Valura AI")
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
st.title("🤖 Valura AI Portfolio Assistant")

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
                st.markdown(f"<div class='chat-message bot-message'>🤖 **Valura AI:** {message['content']}</div>", unsafe_allow_html=True)
    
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
                                        response_placeholder.markdown(f"<div class='chat-message bot-message'>🤖 **Valura AI:** {full_response}▌</div>", unsafe_allow_html=True)
                                    elif data.get('done'):
                                        response_placeholder.markdown(f"<div class='chat-message bot-message'>🤖 **Valura AI:** {full_response}</div>", unsafe_allow_html=True)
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
                st.metric(
                    "💰 Total Invested", 
                    f"₹{summary.get('total_invested', 0):,.2f}"
                )
            with col2:
                st.metric(
                    "📈 Current Value", 
                    f"₹{summary.get('total_current_value', 0):,.2f}"
                )
            with col3:
                return_val = summary.get('total_return', 0)
                return_pct = summary.get('total_return_percent', 0)
                delta_color = "normal" if return_val >= 0 else "inverse"
                st.metric(
                    "📊 Total P&L", 
                    f"₹{return_val:,.2f}",
                    delta=f"{return_pct:.2f}%",
                    delta_color=delta_color
                )
            with col4:
                st.metric(
                    "🏷️ Total Holdings", 
                    portfolio.get('total_holdings', 0)
                )
            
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
        stock_symbol = st.text_input("Enter stock symbol:", placeholder="AAPL, TATASTEEL, RELIANCE, TCS", key="stock_input").upper().strip()
    with col2:
        check_price = st.button("🔍 Get Price", use_container_width=True)
    with col3:
        if st.button("🔄 Clear", use_container_width=True):
            st.session_state.stock_input = ""
            st.rerun()
    
    if check_price and stock_symbol:
        with st.spinner(f"Fetching price for {stock_symbol}..."):
            try:
                response = requests.get(f"{API_URL}/price/{stock_symbol}", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    price = data.get('current_price', 0)
                    
                    if price and price > 0:
                        st.success(f"✅ **{stock_symbol}** Current Price: **₹{price:,.2f}**")
                        
                        # Add to portfolio section
                        st.markdown("---")
                        st.subheader(f"➕ Add {stock_symbol} to Portfolio")
                        
                        col1, col2, col3 = st.columns([2, 2, 1])
                        with col1:
                            shares = st.number_input("Number of shares:", min_value=1, value=1, step=1, key="add_shares")
                        with col2:
                            buy_price = st.number_input("Buy price (₹):", min_value=1.0, value=float(price), step=10.0, key="add_price")
                        with col3:
                            st.write("")
                            st.write("")
                            add_button = st.button(f"➕ Add to Portfolio", use_container_width=True)
                        
                        if add_button:
                            with st.spinner(f"Adding {shares} shares of {stock_symbol}..."):
                                try:
                                    add_response = requests.post(
                                        f"{API_URL}/portfolio/{user_id}/holdings",
                                        json={"symbol": stock_symbol, "shares": shares, "buy_price": buy_price},
                                        timeout=10
                                    )
                                    
                                    if add_response.status_code == 200:
                                        result = add_response.json()
                                        st.session_state.add_success = f"Added {shares} shares of {stock_symbol} at ₹{buy_price}"
                                        st.success(f"✅ {result.get('message', 'Stock added successfully!')}")
                                        st.info("🔄 Redirecting to portfolio dashboard...")
                                        time.sleep(2)
                                        st.session_state.page = "portfolio"
                                        st.rerun()
                                    else:
                                        st.error(f"Failed to add stock. Status: {add_response.status_code}")
                                except Exception as e:
                                    st.error(f"Error adding stock: {str(e)}")
                    else:
                        st.error(f"❌ Could not fetch price for {stock_symbol}. Please check the symbol and try again.")
                else:
                    st.error(f"❌ Could not fetch price for {stock_symbol}. Status: {response.status_code}")
            except requests.exceptions.Timeout:
                st.error("⏰ Request timeout. Please try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    # Popular stocks section
    st.markdown("---")
    st.subheader("📌 Popular Stocks (Click to check)")
    
    popular_stocks = ["AAPL", "GOOGL", "MSFT", "AMZN", "RELIANCE", "TCS", "TATASTEEL", "HDFCBANK", "INFY", "SBIN", "WIPRO", "ITC"]
    
    # Create 4 columns for buttons
    cols = st.columns(4)
    for i, stock in enumerate(popular_stocks):
        with cols[i % 4]:
            if st.button(f"🔍 {stock}", key=f"pop_{stock}"):
                st.session_state.stock_input = stock
                st.rerun()
    
    # Quick add section
    st.markdown("---")
    st.subheader("⚡ Quick Add to Portfolio")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        quick_stock = st.selectbox("Select Stock", popular_stocks[:8], key="quick_stock")
    with col2:
        quick_shares = st.number_input("Shares", min_value=1, value=10, step=10, key="quick_shares")
    with col3:
        st.write("")
        st.write("")
        if st.button("⚡ Quick Add", use_container_width=True):
            with st.spinner("Adding..."):
                try:
                    # Get current price first
                    price_response = requests.get(f"{API_URL}/price/{quick_stock}", timeout=10)
                    if price_response.status_code == 200:
                        current_price = price_response.json().get('current_price', 0)
                        if current_price == 0:
                            current_price = 1000  # Fallback price
                    else:
                        current_price = 1000
                    
                    add_response = requests.post(
                        f"{API_URL}/portfolio/{user_id}/holdings",
                        json={"symbol": quick_stock, "shares": quick_shares, "buy_price": current_price},
                        timeout=10
                    )
                    
                    if add_response.status_code == 200:
                        st.session_state.add_success = f"Added {quick_shares} shares of {quick_stock} at ₹{current_price}"
                        st.success(f"✅ Added {quick_shares} shares of {quick_stock}")
                        st.info("🔄 Redirecting to portfolio...")
                        time.sleep(2)
                        st.session_state.page = "portfolio"
                        st.rerun()
                    else:
                        st.error("Failed to add")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray; font-size: 12px;'>"
    "🤖 Valura AI Portfolio Assistant | Built with FastAPI, Gemini AI, and Streamlit<br>"
    "ℹ️ Portfolio auto-refreshes when enabled | Stock prices from Yahoo Finance"
    "</div>",
    unsafe_allow_html=True
)