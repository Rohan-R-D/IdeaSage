# SmartSage - AI-Based Academic Project Recommendation System

<<<<<<< HEAD
SmartSage is a web application that helps students discover unique and tailored academic project ideas using the Ollama AI API. By analyzing student profiles, skills, interests, and constraints, it generates feasible and industry-relevant project concepts with detailed evaluation scores.

## 🎯 Features

- **Personalized Recommendations**: Generates unique project ideas based on student skills, domain, experience level, and preferences.
- **AI Evaluation**: Scores projects on Uniqueness, Feasibility, Difficulty, Industry Relevance, and Resume Impact.
- **Student Profiles**: Create and manage detailed profiles with skills, domains, expertise levels, constraints, and career goals.
- **Project History**: Stores all past recommendations for easy searching and exploration by email.
- **Production-Grade Resilience**: Handles AI output inconsistencies with multi-level JSON parsing and automatic retry logic.
- **Responsive UI**: Clean, intuitive interface built with HTML5, CSS3, and Bootstrap 5.
- **Concurrent Access**: SQLite with WAL mode and optimized PRAGMA settings for safe concurrent access.

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python Flask |
| **AI Engine** | Ollama (Mistral model by default) |
| **Database** | SQLite with WAL journal mode |
| **Frontend** | HTML5, CSS3, Bootstrap 5 |
| **Testing** | pytest |

## 📁 Project Structure

```
SmartSage/
├── app.py                          # Main Flask application & initialization
├── config.py                       # Configuration management
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .env                            # Environment variables (API keys, secrets)
│
├── database/
│   └── db.py                       # Database initialization, connection management,
│                                   # and CRUD operations with context managers
│
├── routes/                         # Flask blueprints for API endpoints
│   ├── __init__.py                 # Blueprint registration
│   ├── generate_routes.py          # Project generation ('/', '/generate')
│   ├── project_routes.py           # Project detail & retrieval endpoints
│   ├── profile_routes.py           # Student profile management
│   └── api_routes.py               # API endpoints (health check, etc.)
│
├── services/
│   └── ollama_service.py           # AI integration, JSON parsing, validation,
│                                   # and retry logic with error handling
│
├── utils/
│   └── json_parser.py              # Advanced JSON parsing & recovery
│
├── prompts/
│   └── project_prompt.txt          # Prompt template for AI project generation
│
├── templates/
│   ├── base.html                   # Base template (navbar, footer, layout)
│   ├── home.html                   # Landing/home page
│   ├── generate.html               # Student profile form & generation interface
│   ├── profile.html                # User profile view/edit page
│   ├── project_detail.html         # Detailed project view
│   ├── result.html                 # Project recommendations display
│   ├── history.html                # User project history search/view
│   └── dashboard.html              # User dashboard & statistics
│
├── static/
│   └── style.css                   # Custom styling and theme
│
├── tests/
│   ├── test_ollama_service.py      # Unit tests for AI service
│   └── __pycache__/
│
├── Documentation/
│   ├── API_REFERENCE.md            # API endpoint documentation
│   ├── DATABASE_LOCKING_FIX.md      # Technical details on database concurrency
│   ├── IMPLEMENTATION_SUMMARY.md    # High-level implementation overview
│   ├── RECOMMENDATION_SYSTEM.md     # Recommendation algorithm & evaluation logic
│   └── EXECUTION_FLOW_EXAMPLE.py    # Example execution flow documentation
│
└── __pycache__/                    # Python cache (generated automatically)
```

## 🔧 Core Features Explained

### 1. **Production-Grade Resilience Layer**
SmartSage handles inconsistent AI responses gracefully with a multi-level recovery system:

**Truncation Detection & Recovery:**
- Verifies responses end with valid JSON closing bracket
- Auto-retries generation (up to 2 attempts) if incomplete
- Token limit increased from 600 to 1200 to minimize truncation

**Multi-Level JSON Parsing:**
- **Level 1**: Direct `json.loads()` on cleaned response
- **Level 2**: Extract first complete JSON block using bracket matching
- **Level 3**: Fix trailing commas, balance quotes, handle unterminated strings
- **Level 4**: Use `JSONDecoder.raw_decode()` for valid JSON prefixes
- **Level 5**: Substring between first `{` and last `}` with automatic repairs

**Schema Validation:**
- Enforces required structure: `{ projects: [ ... ] }`
- Validates each project has: title, summary, tags, sections
- Type checking for data integrity

**Generation Retries:**
- Up to 2 attempts if parsing or schema validation fails
- Detailed logging for debugging ambiguities
- Returns best valid result or user-friendly error

### 2. **Database Stability**
Eliminated nested database connections to prevent SQLite locking:
- Connection reuse pattern for atomic multi-step transactions
- WAL (Write-Ahead Logging) journal mode for reader/writer concurrency
- Optimized PRAGMA settings for performance and safety
- Context managers ensure proper cleanup in all scenarios

See [DATABASE_LOCKING_FIX.md](DATABASE_LOCKING_FIX.md) for technical deep-dive.

### 3. **Route Organization**
Routes are organized into logical blueprints:
- **generate_routes.py**: Home page & AI project generation
- **profile_routes.py**: Student profile CRUD operations
- **project_routes.py**: Project details & retrieval
- **api_routes.py**: Health checks & utility endpoints

## ⚙️ Setup Instructions

### Prerequisites
- **Python 3.7+** installed
- **Ollama** installed and running locally
  - Download from [ollama.com](https://ollama.com)
  - Ensure the daemon is running: `ollama serve`
  - Default runs on `http://localhost:11434`

### Installation Steps

1. **Clone or Download the Project**
   ```bash
   cd SmartSage
   ```

2. **Create a Virtual Environment** (recommended)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**
   ```bash
   # Create .env file in the project root
   # (copy from .env.example if it exists)
   SECRET_KEY=your_secret_key_here
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=mistral
   ```

5. **Run the Application**
   ```bash
   python app.py
   ```
   The app will start at `http://127.0.0.1:5000`

6. **Access the Application**
   - Open browser: `http://127.0.0.1:5000`
   - Fill in student profile form
   - Click "Generate Project Ideas"
   - View detailed recommendations with scores
   - Check "History" to search past results by email

## 📊 How It Works

1. **Student Input**: User fills profile with skills, domain, experience level
2. **AI Generation**: Ollama generates structured project recommendations
3. **Quality Assurance**: Multi-level parsing and schema validation ensure data integrity
4. **Display**: Projects shown with evaluation scores and detailed descriptions
5. **Persistence**: All recommendations stored in SQLite for later retrieval

## 🧪 Testing

### Run Unit Tests
```bash
pytest tests/test_ollama_service.py -v
```

The test suite validates:
- JSON parsing with malformed inputs (truncated strings, unterminated quotes, etc.)
- Schema validation
- Retry logic
- Error handling

### View Test Examples
```bash
python -m pytest tests/ --tb=short
```

## 📚 Documentation

Detailed technical documentation is available:
- **[API_REFERENCE.md](API_REFERENCE.md)** - Complete API endpoint documentation
- **[DATABASE_LOCKING_FIX.md](DATABASE_LOCKING_FIX.md)** - Database concurrency & WAL mode details
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - High-level architecture overview
- **[RECOMMENDATION_SYSTEM.md](RECOMMENDATION_SYSTEM.md)** - Evaluation & scoring algorithm
- **[EXECUTION_FLOW_EXAMPLE.py](EXECUTION_FLOW_EXAMPLE.py)** - Example execution flow

## 🌐 API Quick Reference

### Route Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page & generation form |
| POST | `/generate` | Generate project recommendations |
| GET | `/profile` | View/manage student profile |
| POST | `/profile` | Update/create student profile |
| GET | `/project/<id>` | View detailed project |
| GET | `/history` | Search & view project history |
| POST | `/history/search` | Query recommendations by email |
| GET | `/api/health` | API health check |

See [API_REFERENCE.md](API_REFERENCE.md) for complete endpoint documentation with request/response examples.

## ⚙️ Configuration

### Environment Variables (.env)
```bash
# Flask Configuration
SECRET_KEY=your-secret-key-here                    # Optional, defaults to 'default_secret_key'

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434             # Ollama server URL (default shown)
OLLAMA_MODEL=mistral                               # AI model to use

# Database
# (automatically configured to use database/smartsage.db)
```

### Config File (config.py)
- `DB_PATH`: SQLite database location (default: `database/smartsage.db`)
- `OLLAMA_MODEL`: Default AI model (configurable via .env)
- `OLLAMA_BASE_URL`: Ollama server address (configurable via .env)

## 🐛 Troubleshooting

### Ollama Connection Issues
**Problem**: "Connection refused" or "Unable to connect to Ollama"
- **Solution**: Ensure Ollama daemon is running
  ```bash
  ollama serve
  ```
- Check OLLAMA_BASE_URL in .env matches your Ollama installation
- Verify model is installed: `ollama list`

### JSON Parsing Errors
**Problem**: "Failed to parse AI response as JSON"
- The system has 5-level fallback parsing; if all fail, check Ollama logs
- Increase token limit in `ollama_service.py` if responses are consistently truncated
- Ensure OLLAMA_MODEL supports the required output format

### Database Locked
**Problem**: "database is locked" SQLite error
- The system prevents this with WAL mode and context managers
- If still occurs, check for multiple concurrent writes
- WAL files (`.db-wal`, `.db-shm`) are normal and safe to leave

### Port Already in Use
**Problem**: "Address already in use [Errno 48/98]"
```bash
# Find process on port 5000 and kill it (macOS/Linux)
lsof -ti:5000 | xargs kill -9

# Windows: use Task Manager or
netstat -ano | findstr :5000
```

### Dependencies Not Installing
**Problem**: `pip install -r requirements.txt` fails
- Ensure Python 3.7+ is installed
- Try upgrading pip: `pip install --upgrade pip`
- Use virtual environment to avoid conflicts

## 📈 Performance Tips

1. **Ollama Model Selection**: 
   - Mistral (default): Fast, 7B params, good quality
   - Larger models: Better quality but slower

2. **Database Optimization**:
   - WAL mode enabled by default for concurrent access
   - Journal file (`-journal`) created automatically for writes
   - Safe to delete `.db-wal` and `.db-shm` only when app is stopped

3. **Token Limits**:
   - Current limit: 1200 tokens (increased from 600)
   - Reduce if generations are slow; increase if truncated

## 🤝 Development

### Adding New Features
1. Create route in appropriate file in `routes/`
2. Add template in `templates/`
3. Register blueprint in `routes/__init__.py`
4. Write tests in `tests/`

### Modifying AI Prompts
Edit `prompts/project_prompt.txt` and restart the application

### Database Schema Changes
1. Modify `init_db()` in `database/db.py`
2. Delete `database/smartsage.db` to reset
3. App will reinitialize on next run

## 📦 Dependencies

```
flask              # Web framework
ollama             # Ollama Python client
python-dotenv      # Environment variable management
pytest             # Testing framework
```

See [requirements.txt](requirements.txt) for exact versions.

## 📝 License

This project is open-source and available for educational purposes.

## 🙋 Support & Feedback

For issues, questions, or suggestions:
1. Check the troubleshooting section above
2. Review detailed documentation files
3. Check application logs (stdout) for error messages
4. Ensure Ollama is running and models are installed

---

**Last Updated**: 2024  
**Project Status**: Active Development  
**Maintained By**: SmartSage Team
=======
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
