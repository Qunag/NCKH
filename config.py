"""Configuration file for Invoice-Contract Audit Agent"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LLAMA_CLOUD_API_KEY = os.getenv("LLAMA_CLOUD_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# Model Configuration
LLM_MODEL = "gpt-4o-mini"  # Affordable and capable. Also try: "gpt-4o", "gpt-3.5-turbo"
TEMPERATURE = 0.1  # Low temperature for more consistent outputs

# Agent Configuration
AGENT_NAME = "Invoice-Contract Audit Agent"
AGENT_DESCRIPTION = "An intelligent agent that audits invoices against contracts, checking prices, legal compliance, and making final judgments."

# Paths
DATA_DIR = "data"
INVOICES_DIR = os.path.join(DATA_DIR, "invoices")
CONTRACTS_DIR = os.path.join(DATA_DIR, "contracts")
OUTPUT_DIR = "outputs"
