# models.py
# This file contains the SQLAlchemy Object-Relational Mapping (ORM) classes
# which define the tables and schemas inside the SQLite/PostgreSQL database.

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, create_engine
from datetime import datetime
from database import Base

class TranslationRequest(Base):
    """
    Table storing the initial request data submitted by the user.
    Tracks the original text, the target languages, and the processing status.
    """
    __tablename__ = "translation_requests"
    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, nullable=False) # The original text to be translated
    languages = Column(String, nullable=False) # Comma-separated string of languages
    status = Column(String, default="in progress", nullable=False) # 'in progress' or 'completed'
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class TranslationResult(Base):
    """
    Table storing each individual completed translation tied to a specific translation request.
    If a user translates text to 3 languages, 3 records are saved here.
    """
    __tablename__ = "translation_results"
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("translation_requests.id"), nullable=False) # Foreign key linking back to the parent request
    language = Column(String, nullable=False) # The specific language to which the text was translated
    translated_text = Column(String, nullable=False) # The translated result
    created_at = Column(DateTime, default=datetime.utcnow)

class IndividualTranslations(Base):
    """
    Ancillary table storing generalized translated text references.
    """
    __tablename__ = "individual_translations"
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("translation_requests.id"), nullable=False)
    translated_text = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

# Database Engine initialization to ensure the tables are bound properly.
engine = create_engine("sqlite:///./alphaloops_translator.db", connect_args={"check_same_thread": False})

# Auto-create all tables in the database if they don't already exist.
Base.metadata.create_all(engine)