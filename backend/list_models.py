"""
Script to list available Gemini models with your API key
"""
import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("ERROR: GEMINI_API_KEY not found in .env file")
    exit(1)

print(f"Using API Key: {GEMINI_API_KEY[:20]}...")
print("\n" + "="*60)
print("AVAILABLE GEMINI MODELS:")
print("="*60 + "\n")

try:
    # Configure Gemini
    genai.configure(api_key=GEMINI_API_KEY)
    
    # List all available models
    models = genai.list_models()
    
    generation_models = []
    
    for model in models:
        # Check if model supports generateContent
        if 'generateContent' in model.supported_generation_methods:
            generation_models.append(model.name)
            print(f"✅ {model.name}")
            print(f"   Display Name: {model.display_name}")
            print(f"   Description: {model.description}")
            print(f"   Supported Methods: {model.supported_generation_methods}")
            print()
    
    print("="*60)
    print(f"TOTAL MODELS SUPPORTING generateContent: {len(generation_models)}")
    print("="*60)
    
    if generation_models:
        print("\n📋 RECOMMENDED MODEL TO USE:")
        # Prefer flash models (faster and free)
        flash_models = [m for m in generation_models if 'flash' in m.lower()]
        if flash_models:
            print(f"   {flash_models[0]}")
        else:
            print(f"   {generation_models[0]}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    print("\nPossible issues:")
    print("1. Invalid API key")
    print("2. Network connection problem")
    print("3. API quota exceeded")
