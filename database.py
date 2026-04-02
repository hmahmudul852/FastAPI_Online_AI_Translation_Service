# database.py
# This file handles the database connection and session management for the FastAPI application.

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import asynccontextmanager

# Define the connection string. Currently using a local SQLite database for easy setup.
SQLALCHEMY_DATABASE_URL = "sqlite:///./alphaloops_translator.db"

# Create the SQLAlchemy engine. 
# check_same_thread=False is required for SQLite to allow multiple threads to access the same connection, typical in FastAPI.
# echo=True prints out all SQL statements to the console for debugging purposes.
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}, echo=True)

# Create a customized Session class. This acts as a factory for creating new database sessions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our ORM models to inherit from.
Base = declarative_base()

# Dependency function to generate and close a database session per API request.
def get_db():
    """
    Yields a database session to a FastAPI endpoint and guarantees 
    that the session is properly closed after the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()