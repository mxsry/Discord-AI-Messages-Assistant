from dotenv import load_dotenv
import os

load_dotenv()
# Load from .env
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")

MAX_SUMMARY_MESSAGES = 150
MAX_CONTEXT_MESSAGES = 20
SUMMARY_CONTEXT_MESSAGES = 50
MAX_PROMPT_CHARS = 30000