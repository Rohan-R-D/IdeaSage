# SmartSage AI - Project Documentation

## 1. Overview
**SmartSage AI** is an intelligent academic project idea generator designed to help students and professionals quickly brainstorm, evaluate, and track potential technical projects based on their skill sets, domain interests, and experience levels.

The application leverages Large Language Models (LLMs)—primarily Google's **Gemini** with a fallback to local **Ollama** models—to generate unique, industry-relevant project cards that include cost estimates, required tech stacks, difficulty ratings, and recommended datasets.

## 2. Tech Stack

### Frontend
- **Framework:** [Next.js](https://nextjs.org/) (App Router, Turbopack)
- **Library:** React 19
- **Styling:** Tailwind CSS v4, Framer Motion (animations), `clsx` & `tailwind-merge`
- **Data Fetching:** Axios
- **Icons & Charts:** Lucide React, Chart.js & react-chartjs-2
- **Utilities:** jsPDF (for exporting project details)

### Backend
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) (Python)
- **Server:** Uvicorn
- **Database ORM:** SQLAlchemy with Alembic for migrations
- **Database Engine:** SQLite (configured by default in [.env](file:///c:/Users/Shreyank/Desktop/SmartSage-project-main/SmartSage-project-main/.env) as [smartsage.db](file:///c:/Users/Shreyank/Desktop/SmartSage-project-main/SmartSage-project-main/backend/smartsage.db))
- **Authentication:** JWT (JSON Web Tokens) via `python-jose` and Passlib (bcrypt)
- **AI Integrations:** `google-generativeai` (Gemini SDK), `httpx` (for asynchronous Ollama API calls)

## 3. How It Works (Architecture)

1. **User Authentication:**
   - Users sign up or log in. Passwords are encrypted using bcrypt. 
   - The backend issues a JWT token, which the frontend stores in `localStorage` and embeds in the `Authorization` header of Axios requests.

2. **Project Generation:**
   - The user fills out parameters (e.g., Domain, Skills, Duration, Team Size, Difficulty).
   - The Next.js frontend sends a POST request to the FastAPI backend.
   - The backend routes the request to [ai_generator.py](file:///c:/Users/Shreyank/Desktop/SmartSage-project-main/SmartSage-project-main/backend/services/ai_generator.py). It constructs an exhaustive prompt and queries the **Google Gemini API** (models like `gemini-2.5-flash` or `gemini-1.5-flash`).
   - If the user prefers a local model (or if configured to fall back), the backend sends the prompt via HTTP to a locally running **Ollama** service (e.g., `mistral` or `llama3`).
   - The AI responds with structured JSON detailing project titles, descriptions, unique scores, architecture, datasets, and timelines.

3. **Data Storage & Interaction:**
   - The generated projects are stored in the SQLite database linked to the user's account.
   - Users can **bookmark** projects and organize them into **custom folders**.
   - An **Analytics** dashboard queries the database to display the user's generation streaks, model usage, and most explored domains via Chart.js visualizations.

## 4. Requirements & Prerequisites

To run this project locally, you need:
- **Node.js** (v18 or higher) & **npm** for the frontend.
- **Python** (v3.10 or higher) for the backend.
- **FastAPI Environment:** Access to `pip` or a virtual environment (`venv`).
- **AI API Keys:** 
  - A [Google AI Studio](https://aistudio.google.com/) API Key placed in your [.env](file:///c:/Users/Shreyank/Desktop/SmartSage-project-main/SmartSage-project-main/.env) file under `GOOGLE_API_KEY`.
- **(Optional) Local AI:** [Ollama](https://ollama.com/) installed and running (`ollama run mistral`) if you prefer running models completely offline.

## 5. Directory Structure Synopsis

- `/frontend/`: Contains the Next.js application, React components, pages (authentication, dashboard, generate), and lib files for the API.
  - `/src/app/`: The Next.js App Router structure.
  - `/src/components/`: Reusable UI elements (cards, forms, charts).
  - `/src/lib/`: Axios interceptors and utility functions.
- `/backend/`: Contains the FastAPI application, database configuration, routes, and AI logic.
  - `main.py`: The entry point and CORS configuration.
  - `models.py` & `schemas.py`: SQLAlchemy database models and Pydantic validation schemas.
  - `/routes/`: API endpoints separated by concern (auth, projects, bookmarks, etc.).
  - `/services/`: Business logic, mainly the `ai_generator.py` and `prompt_builder.py`.
- `.env`: Environment variables (Database URL, JWT Secret, API Keys) shared across the application.
