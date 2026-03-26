import google.generativeai as genai
import os
from config import settings

def main():
    if not settings.GOOGLE_API_KEY:
        with open("gemini_diag.txt", "w") as f:
            f.write("No API key found.")
        return

    genai.configure(api_key=settings.GOOGLE_API_KEY)
    
    output = []
    output.append(f"Testing Gemini Models with key ending in {settings.GOOGLE_API_KEY[-4:]}")
    
    try:
        models = list(genai.list_models())
        output.append(f"Total models found: {len(models)}")
        for m in models:
            output.append(f"Name: {m.name} | Methods: {m.supported_generation_methods}")
            
        # Also test the hardcoded models specifically
        test_names = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
        for name in test_names:
            try:
                model = genai.GenerativeModel(name)
                model.generate_content("hello")
                output.append(f"TEST SUCCESS: {name}")
            except Exception as e:
                output.append(f"TEST FAILED: {name} | Error: {e}")

    except Exception as e:
        output.append(f"CRITICAL ERROR: {e}")

    with open("gemini_diag.txt", "w") as f:
        f.write("\n".join(output))

if __name__ == "__main__":
    main()
