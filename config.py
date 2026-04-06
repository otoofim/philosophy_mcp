"""
Application configuration loaded from environment variables / .env file.
"""

import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL: str = os.getenv("SEP_BASE_URL", "https://plato.stanford.edu")
REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "20"))
USER_AGENT: str = os.getenv("USER_AGENT", "sep-mcp/1.0")

DEFAULT_SEARCH_RESULTS: int = int(os.getenv("DEFAULT_SEARCH_RESULTS", "15"))
DEFAULT_BROWSE_RESULTS: int = int(os.getenv("DEFAULT_BROWSE_RESULTS", "50"))
DEFAULT_NEW_ENTRIES: int = int(os.getenv("DEFAULT_NEW_ENTRIES", "20"))
MAX_SEARCH_RESULTS: int = int(os.getenv("MAX_SEARCH_RESULTS", "50"))

CONTENTS_URL: str = f"{BASE_URL}/contents.html"
NEW_URL: str = f"{BASE_URL}/new.html"
RANDOM_URL: str = f"{BASE_URL}/cgi-bin/encyclopedia/random"
