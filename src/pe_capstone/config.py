import os

from dotenv import load_dotenv

load_dotenv()

NEXUS_API_KEY = os.getenv("nexus_api_key", "")
NEXUS_BASE_URL = os.getenv("NEXUS_BASE_URL", "https://api.nexus.ai/v1")
NOVA_MODEL_ID = os.getenv("NOVA_MODEL_ID", "amazon.nova-lite-v1:0")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# Pricing per 1M tokens (USD) for cost tracking
INPUT_PRICE_PER_1M = float(os.getenv("INPUT_PRICE_PER_1M", "0.06"))
OUTPUT_PRICE_PER_1M = float(os.getenv("OUTPUT_PRICE_PER_1M", "0.24"))