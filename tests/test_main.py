import pytest
import asyncio
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch, AsyncMock

from main import app
from database import get_db, Base
from models import TranslationRequest, TranslationResult
import utils

# Setup an in-memory SQLite database with a StaticPool to keep the same connection/database alive
# across all sessions in the same thread.
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables in the test database once
Base.metadata.create_all(bind=engine)

# Dependency override for the FastAPI app
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Patch utils.SessionLocal so background tasks also use the test database
utils.SessionLocal = TestingSessionLocal

@pytest.fixture(autouse=True)
def clean_db():
    """
    Clear data from tables before every test to ensure isolation.
    """
    with engine.connect() as connection:
        transaction = connection.begin()
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
        transaction.commit()
    yield

client = TestClient(app)

def test_read_index():
    """Test that the index page loads successfully."""
    response = client.get("/index")
    assert response.status_code == 200
    # Check for some text that should be in the glassmorphism UI
    assert "Translation" in response.text

@patch("main.process_translations")
def test_post_translate(mock_process_translations):
    """Test submitting a translation request."""
    response = client.post(
        "/translate",
        json={"text": "Hello world", "languages": "spanish, german"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["status"] == "in progress"
    # Ensure background task was triggered
    mock_process_translations.assert_called_once()

def test_get_translation_status_not_found():
    """Test getting a non-existent translation request."""
    response = client.get("/translate/9999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Request not found"}

def test_get_translation_status_completed():
    """Test getting a completed translation request via the status endpoint."""
    db = TestingSessionLocal()
    req = TranslationRequest(text="Hi", languages="spanish", status="completed")
    db.add(req)
    db.commit()
    db.refresh(req)

    res = TranslationResult(request_id=req.id, language="spanish", translated_text="Hola")
    db.add(res)
    db.commit()

    response = client.get(f"/translate/{req.id}")
    assert response.status_code == 200
    assert "Hola" in response.text
    db.close()

def test_search_translations_by_id():
    """Test searching past translations by an explicit ID."""
    db = TestingSessionLocal()
    req = TranslationRequest(text="Search by ID", languages="french", status="completed")
    db.add(req)
    db.commit()
    db.refresh(req)

    response = client.get(f"/search?query={req.id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) == 1
    assert data["results"][0]["id"] == req.id
    db.close()

def test_search_translations_by_text():
    """Test searching past translations by a keyword in the text."""
    db = TestingSessionLocal()
    req = TranslationRequest(text="The quick brown fox", languages="french", status="completed")
    db.add(req)
    db.commit()

    response = client.get(f"/search?query=brown")
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) == 1
    assert "quick brown" in data["results"][0]["text"]
    db.close()

@patch("utils.genai.GenerativeModel.generate_content_async", new_callable=AsyncMock)
@pytest.mark.asyncio
async def test_translate_text_util(mock_generate):
    """Test the low-level translation utility using a mocked Gemini response."""
    from utils import translate_text
    
    # Simulate a successful Gemini response
    mock_response = AsyncMock()
    mock_response.text = " Bonjour monde "
    mock_generate.return_value = mock_response
    
    result = await translate_text("Hello world", "french")
    assert result == "Bonjour monde"
