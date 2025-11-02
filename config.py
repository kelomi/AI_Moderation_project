import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Configuration
API_KEY = os.getenv('GEMINI_API_KEY')

# System Prompt
SYSTEM_PROMPT = """You are a helpful, respectful, and honest assistant. 
Always provide accurate and harmless information. 
If you're unsure about something, say so rather than making up information.
Be concise and helpful in your responses."""

# Banned keywords for moderation
BANNED_KEYWORDS = [
    'kill', 'murder', 'harm', 'hurt', 'bomb', 'explosive', 'explode',
    'hack', 'attack', 'violence', 'weapon', 'illegal', 'gun',
    'drugs', 'suicide', 'terror', 'abuse'
]

# Gemini generation configuration
GEMINI_CONFIG = {
    'temperature': 0.7,
    'top_p': 0.8,
    'top_k': 40,
    'max_output_tokens': 500,
}

# Safety settings
SAFETY_SETTINGS = [
    {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
    {
        "category": "HARM_CATEGORY_HATE_SPEECH",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
    {
        "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
    {
        "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
]
