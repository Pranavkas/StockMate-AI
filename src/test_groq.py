
import os
from dotenv import load_dotenv
load_dotenv()

from groq import Groq
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

response = client.chat.completions.create(
    model=os.getenv('GROQ_MODEL', 'groq/compound'),
    messages=[{"role": "user", "content": "Say hello in 5 words"}],
    max_tokens=20
)

print("[SUCCESS] Groq works! Response:", response.choices[0].message.content)
