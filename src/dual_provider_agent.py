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
    
    def _init_providers(self):  # FIXED: was __init_providers
        """Initialize both providers"""
        
        # Initialize Groq (Primary)
        groq_key = os.getenv('GROQ_API_KEY')
        if groq_key:
            try:
                from groq import Groq
                self.groq_client = Groq(api_key=groq_key)
                logger.info("✅ Groq (Primary) initialized")
                # Test Groq with a simple call
                try:
                    test_response = self.groq_client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[{"role": "user", "content": "test"}],
                        max_tokens=5
                    )
                    logger.info("✅ Groq test successful")
                except Exception as test_e:
                    logger.warning(f"⚠️ Groq test failed: {test_e}")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Groq: {e}")
        else:
            logger.warning("⚠️ GROQ_API_KEY not found in .env")
        
        # Initialize Gemini (Backup)
        gemini_key = os.getenv('GEMINI_API_KEY')
        if gemini_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=gemini_key)
                self.gemini_model = genai.GenerativeModel('models/gemini-2.0-flash')
                logger.info("✅ Gemini (Backup) initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Gemini: {e}")
        else:
            logger.warning("⚠️ GEMINI_API_KEY not found in .env")
    
    def get_system_prompt(self, portfolio_data: dict) -> str:
        """Create portfolio-aware system prompt"""
        summary = portfolio_data.get('summary', {})
        holdings = portfolio_data.get('holdings', [])
        
        holdings_text = ""
        for h in holdings:
            current_price = h.get('current_price', 0)
            profit_loss_pct = h.get('profit_loss_percent', 0)
            holdings_text += f"- {h['symbol']}: {h['shares']} shares @ ₹{h['buy_price']} (Current: ₹{current_price}, P&L: {profit_loss_pct}%)\n"
        
        return f"""You are Valura AI, a helpful portfolio assistant for a novice investor.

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
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=500,
                stream=True
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"Groq error: {e}")
            raise e
    
    async def _call_gemini(self, user_message: str, system_prompt: str):
        """Call Gemini API with streaming"""
        try:
            full_prompt = f"{system_prompt}\n\nUser: {user_message}\n\nAssistant:"
            response = self.gemini_model.generate_content(full_prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                    
        except Exception as e:
            logger.error(f"Gemini error: {e}")
            raise e
    
    async def get_response(self, user_message: str, portfolio_data: dict):
        """Get response - tries Groq first, then falls back to Gemini"""
        
        system_prompt = self.get_system_prompt(portfolio_data)
        
        # Try Groq (Primary) first
        if self.groq_client:
            try:
                logger.info("🔄 Trying Groq (Primary)...")
                async for chunk in self._call_groq(user_message, system_prompt):
                    yield chunk
                logger.info("✅ Response from Groq (Primary)")
                return
            except Exception as e:
                logger.warning(f"⚠️ Groq failed: {e}. Falling back to Gemini...")
                yield f"[Groq was unavailable, using backup] "
        
        # Fallback to Gemini (Backup)
        if self.gemini_model:
            try:
                logger.info("🔄 Using Gemini (Backup)...")
                async for chunk in self._call_gemini(user_message, system_prompt):
                    yield chunk
                logger.info("✅ Response from Gemini (Backup)")
                return
            except Exception as e:
                logger.error(f"❌ Gemini also failed: {e}")
                # Check if it's a quota error
                if "429" in str(e) or "quota" in str(e).lower():
                    yield "Both AI services are currently rate-limited. Please try again in a few minutes. Your portfolio data is still available in the Portfolio Dashboard tab."
                else:
                    yield f"I'm having technical difficulties. Please try again later. Error: {str(e)}"
        else:
            yield "No AI providers available. Please check your API keys in the .env file."
    
    def get_status(self) -> dict:
        """Get status of both providers"""
        return {
            "groq_available": self.groq_client is not None,
            "gemini_available": self.gemini_model is not None,
            "primary": "Groq" if self.groq_client else "None",
            "backup": "Gemini" if self.gemini_model else "None"
        }

# Singleton instance
_agent_instance = None

def get_agent() -> DualProviderAgent:
    """Get or create the agent instance"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = DualProviderAgent()
    return _agent_instance