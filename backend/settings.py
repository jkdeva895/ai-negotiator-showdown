import os
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()

# ------------------------------
# Negotiation Settings
# ------------------------------

# Time settings
DEFAULT_TIME_LIMIT_SEC = int(os.getenv("TIME_LIMIT_SEC", "180"))  # default 3 minutes
MAX_ROUNDS = int(os.getenv("MAX_ROUNDS", "20"))  # max negotiation rounds

# Scoring weights (profit/savings, character, speed bonus)
WEIGHT_PROFIT_SAVINGS = float(os.getenv("WEIGHT_PROFIT_SAVINGS", "0.4"))
WEIGHT_CHARACTER = float(os.getenv("WEIGHT_CHARACTER", "0.4"))
WEIGHT_SPEED = float(os.getenv("WEIGHT_SPEED", "0.2"))

# ------------------------------
# LLM API Config (for Llama-3-8B)
# ------------------------------

# Base URL for the event-provided API (replace with real endpoint)
LLAMA_API_BASE = os.getenv("LLAMA_API_BASE", "https://AI-Negotiator.showdown.com/v1")

# API key (set this in your .env file for safety)
LLAMA_API_KEY = os.getenv("LLAMA_API_KEY", "")

# Model name (as required by the event)
LLAMA_MODEL = os.getenv("LLAMA_MODEL", "llama-3-8b")
