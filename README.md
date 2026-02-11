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
