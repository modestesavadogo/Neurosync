"""
Configuration constants for NuroSync
"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

# Bot configuration
BOT_NAME = "NuroSync"
BOT_VERSION = "2.0.0"
BOT_DESCRIPTION = "AI-Powered Career Development Assistant"

# Discord limits
MAX_MESSAGE_LENGTH = 2000

# File upload
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Career domains
CAREER_DOMAINS = {
    "engineering": ["software", "hardware", "mechanical", "electrical"],
    "data_science": ["data", "analyst", "scientist", "ml", "ai"],
    "design": ["design", "ux", "ui", "graphic"],
    "business": ["business", "marketing", "sales", "product"],
    "research": ["research", "scientist", "phd"],
    "other": []
}

# Scenario templates
SCENARIO_TEMPLATES = {
    "engineering": [
        "Design an AI system to optimize {process} considering ethical implications.",
        "How would you integrate an AI copilot into {tool} development workflow?",
        "Propose a solution for {problem} using both traditional and AI methods."
    ],
    "data_science": [
        "Build a model to predict {outcome} with limited data. Explain your approach.",
        "How would you validate an AI model for {use_case} in production?",
        "Design a data pipeline for real-time {analysis} with AI components."
    ]
}

# Ensure directories exist
for directory in [DATA_DIR, LOG_DIR]:
    directory.mkdir(parents=True, exist_ok=True)