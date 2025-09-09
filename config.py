import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

# Get Google API key from environment variable
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')

if not GOOGLE_API_KEY:
    raise ValueError("Google API key not found in environment variables")

# Configure the Gemini API
genai.configure(api_key=GOOGLE_API_KEY)

print(f"API Key loaded and configured: {GOOGLE_API_KEY[:10]}...")

# This script is used to safely load and configure the Google Gemini API.
# First, it imports necessary libraries: `os` (to work with environment variables),
# `dotenv` (to read sensitive info like API keys from a hidden .env file), and
# `google.generativeai` (the Gemini AI Python SDK).
# Then it loads the environment variables from the .env file, which keeps your API key private
# instead of writing it directly in the code.
# It checks if the GOOGLE_API_KEY exists, and raises an error if it's missing,
# so that you know your setup is incomplete.
# If the key is found, it configures the Gemini API with this key,
# and finally prints a small confirmation showing only the first 10 characters
# (for security reasons, so the full key is not exposed).
# In short: this file's purpose is just to securely connect your Python project
# with Google Gemini before you start making AI requests.
