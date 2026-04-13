#!/usr/bin/env python3
"""Quick test script for Resume Analyzer setup."""

import sys
from pathlib import Path

# Test imports
try:
    from resume_analyzer import ResumeParser, ResumeAnalyzer
    from hf_agent import HFResumeAgent
    print("✓ All modules imported successfully!")
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Make sure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)

# Test configuration
try:
    from config import HF_MODEL_NAME, USE_QUANTIZATION
    print(f"✓ Configuration loaded")
    print(f"  Model: {HF_MODEL_NAME}")
    print(f"  Quantization: {'Enabled' if USE_QUANTIZATION else 'Disabled'}")
except Exception as e:
    print(f"✗ Configuration error: {e}")
    sys.exit(1)

# Test agent initialization
try:
    print("\n🤖 Initializing Hugging Face LLM Agent...")
    print("   This may take a moment on first run (downloading model)...")
    agent = HFResumeAgent()
    print("✓ Hugging Face agent initialized successfully!")
except Exception as e:
    print(f"✗ Agent initialization error: {e}")
    print("\nTroubleshooting:")
    print("- Make sure you have enough disk space (>5GB for model)")
    print("- Check your internet connection for model download")
    print("- Verify all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)

print("\n✅ All tests passed! Your setup is ready.")
print("\nYou can now:")
print("1. Run the web interface: streamlit run app.py")
print("2. Run the CLI interface: python cli.py")
print("\nFor more information, see README.md")

