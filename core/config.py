import os

from dotenv import load_dotenv

load_dotenv()

#Настройки языковой модели
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")

#Настройки Ollama
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")

# Настройки Headroom
USE_HEADROOM = os.getenv("USE_HEADROOM", "false").lower() == "true"

HEADROOM_BASE_URL = os.getenv(
    "HEADROOM_BASE_URL",
    "http://localhost:8787/v1"
)

# Настройки поиска
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Настройки PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL")
