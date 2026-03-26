import google.generativeai as genai
import os
import json
from config import Config

def generate_projects(profile_data):
    """
    Generates project ideas using Google Gemini API.
    
    Args:
        profile_data (dict): Dictionary containing student profile details.
        
    Returns:
        str: Generated content from Gemini or None if error.
    """
    api_key = Config.GEMINI_API_KEY
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment variables.")
        return None

    try:
        genai.configure(api_key=api_key)
        # using 'gemini-flash-latest' as it's more reliable across regions/versions
        model = genai.GenerativeModel('gemini-flash-latest')
        
        # Load prompt template
        prompt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'prompts', 'project_prompt.txt')
        with open(prompt_path, 'r') as f:
            prompt_template = f.read()
            
        # Format prompt with user data
        prompt = prompt_template.format(
            name=profile_data.get('name', ''),
            level=profile_data.get('level', ''),
            ptype=profile_data.get('ptype', ''),
            domain=profile_data.get('domain', ''),
            skills=profile_data.get('skills', ''),
            experience=profile_data.get('experience', ''),
            time=profile_data.get('time', ''),
            team=profile_data.get('team', ''),
            goal=profile_data.get('goal', '')
        )
        
        response = model.generate_content(prompt)
        
        if response and response.text:
            return response.text
        else:
            print("Error: Empty response from Gemini.")
            return None
            
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return None
