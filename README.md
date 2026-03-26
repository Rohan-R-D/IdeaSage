<<<<<<< HEAD
# SmartSage AI – Intelligent Academic Project Idea Generator

## Abstract

SmartSage AI is an intelligent, AI-powered web application designed to assist engineering students in generating innovative and personalized academic project ideas. The system accepts multiple student-specific parameters, including skills, domain of interest, experience level, time availability, team size, project type, and academic goals, and leverages the power of Large Language Models (LLMs) to generate contextually relevant and original project suggestions. The application employs a two-stage AI generation model to ensure performance optimization and content richness. In the first stage, lightweight project summaries comprising a title, a brief synopsis, and relevant tags are generated and displayed as interactive project cards. In the second stage, when a user selects a specific project, the system generates comprehensive project details such as required technologies, architecture overview, implementation roadmap, and learning resources. The backend is developed using FastAPI and Python, while the frontend is built with Next.js, React, and Tailwind CSS. Artificial intelligence capabilities are powered by Ollama running the Mistral model locally, with an optional integration of the Google Gemini API. The system also includes a Kanban-style task management board, project history tracking, a personalized recommendation engine, and a trending project analytics module, making it a holistic academic mentoring platform for final year engineering students.

## 🚀 Features

-   **AI-Powered Brainstorming**: Generate project ideas using Google Gemini or local Ollama (Mistral/Llama3) models.
-   **Multi-Step Generation**: Tailor results by selecting domains (AI, Web Dev, etc.), tools, and difficulty.
-   **Analytics Dashboard**: Track your brainstorming activity with visual charts and stats.
-   **Project History**: View all previously generated project batches.
-   **Bookmarks & Folders**: Save your favorite ideas and organize them into custom folders.
-   **Premium UI**: A sleek, dark-themed interface built with Next.js and Tailwind CSS.
-   **Detailed Documentation**: Every project comes with a generated architecture, file structure, and timeline.

## 🛠️ Tech Stack

-   **Frontend**: Next.js 14, React, Tailwind CSS, Framer Motion, Chart.js, Axios.
-   **Backend**: FastAPI (Python), SQLAlchemy, Pydantic, JWT Auth.
-   **Database**: SQLite (local) / PostgreSQL (production ready).
-   **AI Integration**: Google Generative AI (Gemini Flash/Pro), Ollama SDK.

## ⚙️ Installation & Setup

### 1. Prerequisites
-   Python 3.9+
-   Node.js 18+
-   Ollama (Optional, for local AI)

### 2. Clone the Repository
```bash
git clone https://github.com/your-username/SmartSage.git
cd SmartSage
```

### 3. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Frontend Setup
```bash
cd ../frontend
npm install
```

### 5. Configuration (.env)
Create a `.env` file in the root directory:
```env
# Database
DATABASE_URL=sqlite:///./backend/smartsage.db

# JWT
SECRET_KEY=your_super_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# AI Keys
GOOGLE_API_KEY=your_gemini_api_key
OLLAMA_BASE_URL=http://localhost:11434

# App
NEXT_PUBLIC_API_URL=http://localhost:8005
```

### 6. Local AI Setup (Ollama)
If you wish to use local models like Mistral or Llama3:
1.  **Install Ollama**: Download from [ollama.com](https://ollama.com).
2.  **Pull the Default Model**:
    ```bash
    ollama pull mistral
    ```
3.  **Start the Service**: Ensure the Ollama app is running on your machine (default port `11434`).
4.  **Configuration**: Verify `OLLAMA_BASE_URL=http://localhost:11434` is set in your `.env`.

## 🏃 Running the Application

### Start the Backend
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8005
```

### Start the Frontend
```bash
cd frontend
npm run dev
```

Visit `http://localhost:3000` to start your brainstorming session!

## 🧪 Seeding Test User
If you want to test the app quickly, run the seeding script:
```bash
cd backend
python seed_user.py
```
- **Email**: `test@smartsage.com`
- **Password**: `password123`

## 🐳 Docker Deployment
The project includes a `docker-compose.yml` for containerized environments:
```bash
docker-compose up --build
```

---
*Built with ❤️ for Students and Innovators.*
=======
# SmartSage - AI-Based Academic Project Recommendation System

SmartSage is a web application that helps students find unique and tailored academic project ideas using Google's Gemini AI. By analyzing student profiles, skills, and constraints, it generates feasible and industry-relevant project concepts with evaluation scores.

## Features

- **Personalized Recommendations**: Generates 3 unique project ideas based on student skills, domain, and experience.
- **AI Evaluation**: Scores projects on Uniqueness, Feasibility, Difficulty, Industry Relevance, and Resume Impact.
- **History Tracking**: Stores past recommendations for easy access.
- **Clean UI**: Responsive interface built with Bootstrap.

## Tech Stack

- **Backend**: Python Flask
- **AI Engine**: Google Gemini API (gemini-1.5-flash)
- **Database**: SQLite
- **Frontend**: HTML, CSS, Bootstrap 5

## Project Structure

```
ProjectSage/
│
├── app.py                  # Main Flask application
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
│
├── services/
│   └── gemini_service.py   # Google Gemini API integration
│
├── prompts/
│   └── project_prompt.txt  # AI prompt template
│
├── database/
│   └── db.py               # Database connection and queries
│
├── templates/
│   ├── index.html          # User input form
│   ├── result.html         # Project recommendations display
│   └── history.html        # User history view
│
├── static/
│   └── style.css           # Custom styling
│
└── README.md               # Project documentation
```

## Setup Instructions

1.  **Prerequisites**: Ensure you have Python installed.

2.  **Install Dependencies**:
    Navigate to the project directory and install the required packages:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment**:
    - Copy `.env.example` to a new file named `.env`:
      ```bash
      cp .env.example .env
      # On Windows: copy .env.example .env
      ```
    - Open `.env` and replace `your_api_key_here` with your actual Google Gemini API Key.
    - (Optional) Update `SECRET_KEY` for session security.

4.  **Run the Application**:
    ```bash
    python app.py
    ```

5.  **Access the App**:
    Open your web browser and go to: `http://127.0.0.1:5000`

## Usage

1.  Fill in the "Student Profile & Preferences" form.
2.  Click "Generate Project Ideas".
3.  View the detailed project cards and scores.
4.  Visit the "History" tab to search for past results using your email.

## License

This project is open-source and available for educational purposes.
>>>>>>> 123954ae025f9cc16633fe3d4b756db2bc86266e
