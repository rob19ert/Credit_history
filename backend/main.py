import os
import shutil
import uuid
from typing import List
from fastapi import FastAPI, UploadFile, File, Body, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from services.pdf_extractor import extract_text
from services.anonymizer import anonymize_text
from services.parser import parse_credit_data
from services.scorer import calculate_risk_score
from services.analyzer import calculate_detailed_analysis
from services.llm_advisor import generate_recommendations_stream
from services.pdf_generator import create_summary_pdf

from routers import auth
from routers.auth import get_current_user
import models
import schemas
from database import get_db

app = FastAPI(title="Credit Report Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", 
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# Ensure storage directories exist
UPLOAD_DIR = "uploads"
SUMMARY_DIR = "temp"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(SUMMARY_DIR, exist_ok=True)

class AdviceRequest(BaseModel):
    parsed_data: dict
    scoring_result: dict
    analyzer_result: dict = None

class ReportData(BaseModel):
    parsed_data: dict
    scoring_result: dict
    analyzer_result: dict = None
    llm_advice: str

@app.post("/upload")
async def upload_reports(
    files: List[UploadFile] = File(...), 
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    raw_texts = []
    user_upload_dir = os.path.join(UPLOAD_DIR, str(current_user.id))
    os.makedirs(user_upload_dir, exist_ok=True)

    for file in files:
        # Save file permanently
        file_ext = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{file_ext}"
        file_path = os.path.join(user_upload_dir, unique_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Extract text for processing
        try:
            text = extract_text(file_path)
            raw_texts.append(text)
            
            # Save to DB
            db_doc = models.Document(
                filename=file.filename,
                file_path=file_path,
                file_type="upload",
                user_id=current_user.id
            )
            db.add(db_doc)
        except Exception as e:
            # If extraction fails, we still keep the file but maybe log error
            print(f"Error extracting text from {file.filename}: {e}")
    
    db.commit()

    combined_text = anonymize_text("\n\n".join(raw_texts))
    parsed_data = parse_credit_data(combined_text)

    scoring_result = calculate_risk_score(parsed_data)
    analyzer_result = calculate_detailed_analysis(parsed_data)

    return {
        "status": "success",
        "parsed_data": parsed_data,
        "scoring_result": scoring_result,
        "analyzer_result": analyzer_result
    }

@app.post("/stream-advice")
async def stream_advice(request: AdviceRequest):
    """
    Эндпоинт для потоковой передачи советов от ИИ.
    """
    return StreamingResponse(
        generate_recommendations_stream(request.parsed_data, request.scoring_result, request.analyzer_result),
        media_type="text/event-stream"
    )

@app.post("/generate-pdf")
async def generate_pdf(
    data: ReportData, 
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_summary_dir = os.path.join(SUMMARY_DIR, str(current_user.id))
    os.makedirs(user_summary_dir, exist_ok=True)
    
    filename = f"summary_{uuid.uuid4().hex}.pdf"
    file_path = os.path.join(user_summary_dir, filename)
    
    create_summary_pdf(data.parsed_data, data.scoring_result, data.llm_advice, file_path, data.analyzer_result)
    
    # Save to DB
    db_doc = models.Document(
        filename="Detailed_Credit_Report.pdf",
        file_path=file_path,
        file_type="summary",
        user_id=current_user.id
    )
    db.add(db_doc)
    db.commit()
    
    return FileResponse(path=file_path, filename="Detailed_Credit_Report.pdf")

@app.get("/api/documents", response_model=List[schemas.DocumentResponse])
async def list_documents(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Document).filter(models.Document.user_id == current_user.id).order_by(models.Document.created_at.desc()).all()

@app.get("/api/documents/{doc_id}")
async def get_document(
    doc_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    doc = db.query(models.Document).filter(models.Document.id == doc_id, models.Document.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if not os.path.exists(doc.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
        
    return FileResponse(path=doc.file_path, filename=doc.filename)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)
