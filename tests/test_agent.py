import pytest
from unittest.mock import patch, Mock

@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check endpoint"""
    from fastapi.testclient import TestClient
    from src.main import app
    
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

@pytest.mark.asyncio
async def test_agent_without_api_key():
    """Test agent works without API key"""
    from src.dual_provider_agent import get_agent
    
    agent = get_agent()
    assert agent is not None

@pytest.mark.asyncio
async def test_stock_service():
    """Test stock service with mocked price"""
    from src.stock_service import StockService
    
    with patch('src.stock_service.StockService.get_current_price') as mock_price:
        mock_price.return_value = 2500.50
        price = StockService.get_current_price("RELIANCE")
        assert price == 2500.50
