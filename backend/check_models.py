import os
import google.generativeai as genai
from config import settings

def list_models():
    if not settings.GOOGLE_API_KEY:
        print("Error: GOOGLE_API_KEY not found in settings.")
        return
    
    genai.configure(api_key=settings.GOOGLE_API_KEY)
    print(f"API Key: {settings.GOOGLE_API_KEY[:5]}...{settings.GOOGLE_API_KEY[-4:]}")
    print("Listing ALL models:")
    try:
        models = genai.list_models()
        for m in models:
            methods = ", ".join(m.supported_generation_methods)
            print(f"Name: {m.name} | Methods: {methods}")
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_models()
