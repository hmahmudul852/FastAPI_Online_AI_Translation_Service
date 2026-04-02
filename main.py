import logging
from fastapi import FastAPI, BackgroundTasks, HTTPException, Depends, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from schemas import TranslationRequestSchema
from typing import List
from utils import translate_text, process_translations

# db related #  #
from database import engine, SessionLocal, get_db
import models 
from models import TranslationRequest, TranslationResult, IndividualTranslations
models.Base.metadata.create_all(engine)
#       #       #


#####################################################################################################
#####################################################################################################
app = FastAPI()

# Configure logging
logging.basicConfig(level=logging.INFO)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

templates = Jinja2Templates(directory="templates")

@app.get("/index", response_class=HTMLResponse)
async def read_index(request: Request):
    """
    Renders the main translation UI where users can input text and search past translations.
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/translate")
async def translate(request: TranslationRequestSchema, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Accepts new translation requests via JSON payload.
    Creates a database record with 'in progress' status and dispatches
    a Background Task to call Google Gemini asynchronously without blocking the user.
    """
    # Convert the languages string to a list
    languages_list = [lang.strip() for lang in request.languages.split(',')]

    request_data = models.TranslationRequest(
        text=request.text,
        languages=request.languages
    )
    db.add(request_data)
    db.commit()
    db.refresh(request_data)

    # Dispatch the heavylifting background task
    background_tasks.add_task(process_translations, request_data.id, request.text, languages_list)
    return {"id": request_data.id, "status": request_data.status}


@app.get("/translate/{request_id}")
async def get_translation_status(request_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Serves the dynamic results dashboard for a specific translation request.
    If the translation is still running, it serves the HTML with an 'in progress' flag 
    so the UI can automatically poll and refresh the page for the user.
    """
    request_obj = db.query(TranslationRequest).filter(TranslationRequest.id == request_id).first()
    if not request_obj:
        raise HTTPException(status_code=404, detail="Request not found")
    translations = []
    if request_obj.status == "completed":
        translations = db.query(TranslationResult).filter(TranslationResult.request_id == request_id).all()
    return templates.TemplateResponse("results.html", {"request": request, "translations": translations, "status": request_obj.status, "request_id": request_id})

@app.get("/search")
async def search_translations(query: str, db: Session = Depends(get_db)):
    """
    API endpoint that queries the database for past Translation Requests.
    Allows searching either by explicit Translation ID (e.g. 5) or matching
    the source text using a case-insensitive LIKE lookup. Responses are sent 
    back as JSON so the Frontend can render them cleanly.
    """
    if not query.strip():
        return {"results": []}
    
    query = query.strip()
    if query.isdigit():
        # Search by translation ID
        search_id = int(query)
        requests = db.query(TranslationRequest).filter(
            TranslationRequest.id == search_id
        ).all()
    else:
        # Fallback search on the source text using LIKE
        requests = db.query(TranslationRequest).filter(
            TranslationRequest.text.ilike(f"%{query}%")
        ).order_by(TranslationRequest.created_at.desc()).all()
    
    results = []
    # Serialize DB models into lightweight JSON dictionaries
    for req in requests:
        results.append({
            "id": req.id,
            "text": req.text,
            "languages": req.languages,
            "status": req.status,
            "created_at": req.created_at.strftime("%Y-%m-%d %H:%M") if req.created_at else ""
        })
    return {"results": results}

