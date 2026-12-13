import os

from dotenv import load_dotenv

load_dotenv()

# Настройки Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

# Настройки поиска
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Настройки PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL")
