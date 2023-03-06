"""
Configuration file for the Inspection Report Generator.
Loads environment variables and provides configuration settings.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Report Configuration
DEFAULT_OUTPUT_DIR = "reports"
REPORT_TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
