import os
from dotenv import load_dotenv

load_dotenv()

class Config:
<<<<<<< HEAD
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_key')
    DB_PATH = 'database/smartsage.db'
    OLLAMA_MODEL = 'mistral'
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
=======
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_key')
    DB_PATH = 'database/smartsage.db'
>>>>>>> 123954ae025f9cc16633fe3d4b756db2bc86266e
