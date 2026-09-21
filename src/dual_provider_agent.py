import os
import logging
from typing import AsyncGenerator
from dotenv import load_dotenv  # FIXED: was 'from django import load_dotenv'

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DualProviderAgent:
    """AI agent with Groq as primary and Gemini as backup"""
    
    def __init__(self):
        self.groq_client = None
        self.gemini_model = None
        self._init_providers()  # FIXED: was self.__init_providers()
    
    def _init_providers(self):
        """Initialize Groq provider"""
        # Initialize Groq (Only Provider)
        groq_key = os.getenv('GROQ_API_KEY')
        self.groq_model = os.getenv('GROQ_MODEL', 'groq/compound')
        if groq_key:
            try:
                from groq import Groq
                self.groq_client = Groq(api_key=groq_key)
                logger.info(f"[SUCCESS] Groq initialized with model {self.groq_model}")
                # Test Groq with a simple call
                try:
                    test_response = self.groq_client.chat.completions.create(
                        model=self.groq_model,
                        messages=[{"role": "user", "content": "test"}],
                        max_tokens=5
                    )
                    logger.info("[SUCCESS] Groq test successful")
                except Exception as test_e:
                    logger.warning(f"[WARNING] Groq test failed: {test_e}")
            except Exception as e:
                logger.error(f"[ERROR] Failed to initialize Groq: {e}")
        else:
            logger.warning("[WARNING] GROQ_API_KEY not found in .env")
        
        # Disable Gemini completely
        self.gemini_model = None
        logger.info("[INFO] Gemini backup disabled as requested")
    
    def get_system_prompt(self, portfolio_data: dict) -> str:
        """Create portfolio-aware system prompt"""
        summary = portfolio_data.get('summary', {})
        holdings = portfolio_data.get('holdings', [])
        
        holdings_text = ""
        for h in holdings:
            current_price = h.get('current_price', 0)
            profit_loss_pct = h.get('profit_loss_percent', 0)
            holdings_text += f"- {h['symbol']}: {h['shares']} shares @ ₹{h['buy_price']} (Current: ₹{current_price}, P&L: {profit_loss_pct}%)\n"
        
        return f"""You are StockMate-AI, a helpful portfolio assistant for a novice investor.
 
PORTFOLIO SUMMARY:
Total Invested: ₹{summary.get('total_invested', 0):,.2f}
Current Value: ₹{summary.get('total_current_value', 0):,.2f}
Total Return: {summary.get('total_return_percent', 0):.2f}%
 
HOLDINGS:
{holdings_text if holdings_text else 'No holdings yet. Add stocks to get started!'}
 
Guidelines:
- Be friendly and helpful
- Use the actual data above to answer questions
- Keep responses concise (2-3 sentences)
- Don't give specific buy/sell recommendations
- Explain investment concepts in simple terms
 
Answer the user's question based on their portfolio data."""
    
    async def _call_groq(self, user_message: str, system_prompt: str):
        """Call Groq API with streaming"""
        try:
            response = self.groq_client.chat.completions.create(
                model=self.groq_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=400,
                stream=True
            )
            
            for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if delta and getattr(delta, 'content', None):
                        yield delta.content
                    
        except Exception as e:
            logger.error(f"Groq error: {e}")
            raise e
    
    async def _call_gemini(self, user_message: str, system_prompt: str):
        """No-op backup method"""
        yield "Gemini backup is disabled."
    
    async def get_response(self, user_message: str, portfolio_data: dict):
        """Get response - queries Groq only"""
        
        system_prompt = self.get_system_prompt(portfolio_data)
        
        if self.groq_client:
            try:
                logger.info("[INFO] Requesting response from Groq...")
                async for chunk in self._call_groq(user_message, system_prompt):
                    yield chunk
                logger.info("[SUCCESS] Response from Groq completed")
                return
            except Exception as e:
                logger.error(f"[ERROR] Groq request failed: {e}")
                yield f"I'm having technical difficulties communicating with the AI service. Please try again later. (Error: {str(e)})"
        else:
            yield "Groq AI service is not initialized. Please verify your GROQ_API_KEY in the .env file."
    
    def get_status(self) -> dict:
        """Get status of both providers"""
        return {
            "groq_available": self.groq_client is not None,
            "gemini_available": False,
            "primary": "Groq" if self.groq_client else "None",
            "backup": "None"
        }

# Singleton instance
_agent_instance = None

def get_agent() -> DualProviderAgent:
    """Get or create the agent instance"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = DualProviderAgent()
    return _agent_instance