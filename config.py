import os
from dotenv import load_dotenv

load_dotenv()

# Hugging Face Model Configuration
# Available models:
# - "google/flan-t5-base" (lightweight, fast, recommended) ⭐ 
# - "tiiuae/falcon-rw-1b" (1B params, requires more memory)
# - "TinyLlama/TinyLlama-1.1B-Chat-v1.0" (alternative)
# - "mistralai/Mistral-7B-Instruct-v0.2" (better quality, requires more memory)
HF_MODEL_NAME = os.getenv("HF_MODEL_NAME", "google/flan-t5-base")
USE_QUANTIZATION = os.getenv("USE_QUANTIZATION", "False").lower() == "true"

# Application Settings
MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
CHAT_HISTORY_LIMIT = 20
MAX_TOKENS_PER_GENERATION = 1024
