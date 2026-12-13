from core.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    TAVILY_API_KEY,
    DATABASE_URL
)

print("Конфигурация загружена!")
print("GEMINI_API_KEY:", "указан" if GEMINI_API_KEY else "не указан")
print("GEMINI_MODEL:", GEMINI_MODEL)
print("TAVILY_API_KEY:", "указан" if TAVILY_API_KEY else "не указан")
print("DATABASE_URL:", "указан" if DATABASE_URL else "не указан")
