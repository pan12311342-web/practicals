import os
from dotenv import load_dotenv
load_dotenv()
print('GEMINI_API_KEY:', 'OK' if os.getenv('GEMINI_API_KEY') else 'MISSING')
print('LLM_MODEL:', os.getenv('LLM_MODEL','gemini-2.5-flash'))
