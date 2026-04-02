import os
import google.generativeai as genai
from sqlalchemy.orm import Session
from models import TranslationRequest, TranslationResult, IndividualTranslations
from datetime import datetime
from database import get_db, SessionLocal
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv(".env")
api_key = os.getenv("GOOGLE_API_KEY")

# Set Google Gemini API key
genai.configure(api_key=api_key)

async def translate_text(text: str, language: str) -> str:
    """
    Asynchronously reaches out to the Google Gemini AI Model to translate text.
    
    Args:
        text (str): The source text to translate.
        language (str): The target language requested.
        
    Returns:
        str: The translated text directly from Gemini, or an error string if the API fails.
    """
    try:
        model = genai.GenerativeModel("gemini-flash-latest")
        response = await model.generate_content_async(
            f"Translate the following text to {language}. Only return the translated text and nothing else. \nText: {text}"
        )
        return response.text.strip()
    except Exception as e:
        print(f"Error translating to {language}: {e}")
        return f"Error: Unable to translate to {language}"

async def process_translations(request_id: int, text: str, languages: List[str]):
    """
    Background Task: Processes translations for each requested language.
    Updates the database with the results as each language finishes.
    Finally, updates the parent translation request status to 'completed'.
    """
    session = SessionLocal()
    try:
        for language in languages:
            language = language.strip()
            if not language:
                continue
            translated_text = await translate_text(text, language)
            translation_result = TranslationResult(
                request_id=request_id, language=language, translated_text=translated_text
            )
            individual_translation = IndividualTranslations(
                request_id=request_id, translated_text=translated_text
            )
            session.add(translation_result)
            session.add(individual_translation)
            session.commit()
        request = session.query(TranslationRequest).filter(TranslationRequest.id == request_id).first()
        if request:
            request.status = "completed"
            request.updated_at = datetime.utcnow()
            session.add(request)
            session.commit()
    except Exception as e:
        print(f"Background task failed: {e}")
    finally:
        session.close()