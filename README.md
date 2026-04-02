# Online AI Translation Service (FastAPI + Google Gemini)

A premium, state-of-the-art web application providing instantaneous, multi-language translations powered by the Google Gemini AI Model. This app boasts an elegant, responsive "Glassmorphism" UI with dark-mode aesthetic. 

## 🚀 Features
* **Google Gemini AI Backend**: Accurate and incredibly fast translation processing.
* **Responsive Modern UI**: Animations, loader states, glassmorphism designs, and smooth page transitions built in Vanilla CSS!
* **Asynchronous Execution**: Translations execute via FastAPI's `BackgroundTasks`, never blocking the system. The front-end smart-polls until completion!
* **Robust Database Storage**: Your translations are automatically persisted via `SQLAlchemy`.
* **Universal Search Bar**: Instantly find previously saved translations by typing in their Translation ID or any keywords matching their source text.

## ⚙️ Tech Stack
* **Python**: Backend Core
* **FastAPI**: API logic & Router
* **Pydantic**: JSON Schema Validation
* **SQLAlchemy**: SQLite integration
* **Google Generative AI**: LLM inference
* **Jinja2 + Vanilla CSS + HTML5**: Interactive UI rendering

---

## 💻 Setup & Installation Instructions

1. **Clone & Virtual Environment**
First, ensure you are using Python 3.10+ (Tested successfully up to 3.13).
Open your terminal and create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Environment Setup (.env)**
Ensure you have a `.env` file in the root directory that contains your Google API key:
```env
GOOGLE_API_KEY=your_actual_gemini_key_here
```

4. **Boot Up The SQLite Database & Web Server**
To run the server dynamically on port `8000`:
```bash
uvicorn main:app --reload --port 8000
```
> **Note**: `models.py` uses `check_same_thread=False` and automatically initializes `alphaloops_translator.db` via SQLite! All data is inherently safely stored locally without needing heavy servers or Docker Compose!

---

## 🛠️ Testing & Using the Application
1. **Access the Application**:
   Navigate your browser to: [http://127.0.0.1:8000/index](http://127.0.0.1:8000/index)

2. **Run a Translation**:
   - In the "Text to Translate" box, enter any phrase (e.g. *"Hello world, this is a beautiful app!"*)
   - In the target languages box, comma separate your languages: `French, Spanish, German`
   - Click **Translate Now**. The system will elegantly load, navigate to the dynamically polling results page, and spin until Google Gemini generates all 3 translations.

3. **Search the Database**:
   - Return to the index page and try typing `1`, or fragments of text like `Hello world` into the **"Past Translations"** search bar. 
   - A grid of results will immediately append themselves. Clicking any box directly reopens that specific completed translation!

---

## 🧪 Running Tests

The project includes a robust test suite using `pytest` to ensure API reliability and AI integration logic.

### 1. Install Testing Dependencies
If you haven't already, install the required testing packages:
```bash
pip install pytest httpx pytest-asyncio
```

### 2. Run the Test Suite
Execute the following command from the project root:
```bash
export PYTHONPATH=$PYTHONPATH:.
pytest tests/ -v
```

### What is being tested?
* **UI Routes**: Verifies that the `/index` page and result pages load correctly.
* **API Endpoints**: Validates `/translate` (POST) and `/search` (GET) logic.
* **AI Utilities**: Mocks the Google Gemini API to test translation string processing without using real API credits.
* **Database Isolation**: Uses an in-memory SQLite database to ensure tests don't overwrite your actual translation data.

