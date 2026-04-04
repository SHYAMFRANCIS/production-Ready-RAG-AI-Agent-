import os
from llama_index.llms.gemini import Gemini

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("No API key found")
    exit(1)

try:
    llm = Gemini(api_key=api_key)
    # Try a simple call
    response = llm.complete("Hello")
    print("API key is valid. Response:", response)
except Exception as e:
    print("API key is invalid or error:", str(e))
