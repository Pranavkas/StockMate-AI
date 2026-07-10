
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import AsyncGenerator
import json
from .database import execute_query
from .stock_service import StockService
from .dual_provider_agent import get_agent

app = FastAPI(title="StockMate-AI Portfolio Assistant")

class ChatRequest(BaseModel):
    message: str
    user_id: int = 1

class AddHoldingRequest(BaseModel):
    symbol: str
    shares: float
    buy_price: float

@app.get("/")
async def root():
    agent = get_agent()
    return {
        "message": "StockMate-AI Portfolio Assistant API",
        "status": "running",
        "ai_providers": agent.get_status()
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/portfolio/{user_id}")
async def get_portfolio(user_id: int):
    """Get user's portfolio holdings with real-time prices"""
    
    query = """
        SELECT h.id, h.symbol, h.shares, h.buy_price, h.buy_date
        FROM holdings h
        JOIN portfolios p ON h.portfolio_id = p.id
        WHERE p.user_id = %s
    """
    holdings = execute_query(query, (user_id,), fetch_all=True)
    
    if holdings is None:
        holdings = []
    
    # Get real-time prices
    stock_prices = StockService.get_portfolio_prices(holdings)
    
    # Calculate returns
    enhanced_holdings = []
    total_current_value = 0
    total_invested = 0
    
    for holding in holdings:
        symbol = holding.get('symbol')
        current_price = stock_prices.get(symbol, 0)
        shares = float(holding.get('shares', 0))
        buy_price = float(holding.get('buy_price', 0))
        
        invested = shares * buy_price
        current_value = shares * current_price
        profit_loss = current_value - invested
        profit_loss_percent = (profit_loss / invested * 100) if invested > 0 else 0
        
        enhanced_holdings.append({
            'id': holding['id'],
            'symbol': holding['symbol'],
            'shares': shares,
            'buy_price': buy_price,
            'current_price': current_price,
            'invested': round(invested, 2),
            'current_value': round(current_value, 2),
            'profit_loss': round(profit_loss, 2),
            'profit_loss_percent': round(profit_loss_percent, 2)
        })
        
        total_current_value += current_value
        total_invested += invested
    
    total_return = total_current_value - total_invested
    total_return_percent = (total_return / total_invested * 100) if total_invested > 0 else 0
    
    return {
        "user_id": user_id,
        "holdings": enhanced_holdings,
        "total_holdings": len(holdings),
        "summary": {
            "total_invested": round(total_invested, 2),
            "total_current_value": round(total_current_value, 2),
            "total_return": round(total_return, 2),
            "total_return_percent": round(total_return_percent, 2)
        }
    }

@app.post("/portfolio/{user_id}/holdings")
async def add_holding(user_id: int, holding: AddHoldingRequest):
    """Add a new holding to user's portfolio"""
    
    portfolio = execute_query(
        "SELECT id FROM portfolios WHERE user_id = %s LIMIT 1",
        (user_id,), fetch_one=True
    )
    
    if not portfolio:
        portfolio_id = execute_query(
            "INSERT INTO portfolios (user_id) VALUES (%s)",
            (user_id,), commit=True
        )
        portfolio = {'id': portfolio_id}
    
    query = """
        INSERT INTO holdings (portfolio_id, symbol, shares, buy_price, buy_date)
        VALUES (%s, %s, %s, %s, CURDATE())
    """
    
    holding_id = execute_query(
        query, 
        (portfolio['id'], holding.symbol.upper(), float(holding.shares), float(holding.buy_price)),
        commit=True
    )
    
    return {
        "message": f"Added {holding.shares} shares of {holding.symbol.upper()} @ ₹{holding.buy_price}",
        "holding_id": holding_id
    }

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat with Groq primary, Gemini backup"""
    
    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            # Get portfolio data
            portfolio_response = await get_portfolio(request.user_id)
            portfolio_data = portfolio_response
            
            # Get AI response with auto-failover
            agent = get_agent()
            async for chunk in agent.get_response(request.message, portfolio_data):
                yield f"data: {json.dumps({'content': chunk})}\n\n"
            
            yield f"data: {json.dumps({'done': True})}\n\n"
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            yield f"data: {json.dumps({'content': error_msg})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/price/{symbol}")
async def get_stock_price(symbol: str):
    """Get real-time price for a single stock"""
    price = StockService.get_current_price(symbol)
    return {"symbol": symbol.upper(), "current_price": price}

@app.get("/ai/status")
async def get_ai_status():
    """Get status of AI providers"""
    agent = get_agent()
    return agent.get_status()
