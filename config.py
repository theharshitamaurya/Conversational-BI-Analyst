import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # ---- LLM / Provider settings ----
    # Primary provider: Groq (default)
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    # Optional: OpenAI-style config (kept for future use)
    # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    # MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

    # Generation settings
    TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))

    # ---- MongoDB connection settings ----
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "business_intelligence_db")

    # ---- MongoDB Collections ----
    MONGO_COLLECTION_SALES = os.getenv("MONGO_COLLECTION_SALES", "sales")
    MONGO_COLLECTION_CUSTOMERS = os.getenv("MONGO_COLLECTION_CUSTOMERS", "customers")
    MONGO_COLLECTION_FEEDBACK = os.getenv("MONGO_COLLECTION_FEEDBACK", "feedback")
    MONGO_COLLECTION_ORDERS = os.getenv("MONGO_COLLECTION_ORDERS", "orders")

config = Config()
