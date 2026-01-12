#!/usr/bin/env python3
"""
FastAPI server for Legal Document Data Extractor.
Provides REST API for document upload and extraction.
"""

import os
import sys
import json
import uuid
import asyncio
from pathlib import Path
from typing import Optional
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.parser import DocumentParser
from src.extractor import LegalDocumentExtractor
from src.formatter import to_json, to_markdown, to_advisor_summary, to_dict

# Create uploads directory
UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="Legal Document Extractor",
    description="AI-powered extraction of data from wills, trusts, and estate documents",
    version="1.0.0"
)

# CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for extraction jobs
extraction_jobs = {}


class ExtractionJob(BaseModel):
    id: str
    filename: str
    status: str  # pending, processing, completed, failed
    created_at: str
    result: Optional[dict] = None
    error: Optional[str] = None


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main page."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.post("/api/upload")
async def upload_document(
    file: UploadFile = File(...),
    provider: str = Form(default="openai"),
    api_key: Optional[str] = Form(default=None)
):
    """
    Upload a document for extraction.
    Returns a job ID to track progress.
    """
    # Validate file type
    allowed_extensions = {'.pdf', '.docx', '.doc', '.txt', '.md'}
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}. Allowed: {allowed_extensions}"
        )
    
    # Generate job ID
    job_id = str(uuid.uuid4())[:8]
    
    # Save uploaded file
    file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
    content = await file.read()
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    # Create job record
    job = ExtractionJob(
        id=job_id,
        filename=file.filename,
        status="pending",
        created_at=datetime.now().isoformat()
    )
    extraction_jobs[job_id] = {
        "job": job,
        "file_path": str(file_path),
        "provider": provider,
        "api_key": api_key
    }
    
    # Start extraction in background
    asyncio.create_task(run_extraction(job_id))
    
    return {"job_id": job_id, "status": "pending", "filename": file.filename}


async def run_extraction(job_id: str):
    """Run extraction in background."""
    job_data = extraction_jobs.get(job_id)
    if not job_data:
        return
    
    job = job_data["job"]
    job.status = "processing"
    
    try:
        # Parse document
        parser = DocumentParser()
        parsed = parser.parse(job_data["file_path"])
        
        # Get API key from form or environment
        api_key = job_data.get("api_key")
        provider = job_data.get("provider", "openai")
        
        if not api_key:
            if provider == "openai":
                api_key = os.getenv("OPENAI_API_KEY")
            else:
                api_key = os.getenv("ANTHROPIC_API_KEY")
        
        if not api_key:
            raise ValueError(f"No API key provided. Set {provider.upper()}_API_KEY or provide in form.")
        
        # Extract
        extractor = LegalDocumentExtractor(
            provider=provider,
            api_key=api_key
        )
        result = extractor.extract(parsed)
        
        if result.success:
            job.status = "completed"
            job.result = to_dict(result.document)
        else:
            job.status = "failed"
            job.error = result.error
            
    except Exception as e:
        job.status = "failed"
        job.error = str(e)
    
    finally:
        # Clean up uploaded file
        try:
            os.remove(job_data["file_path"])
        except:
            pass


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    """Get extraction job status and results."""
    job_data = extraction_jobs.get(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_data["job"]
    
    return {
        "id": job.id,
        "filename": job.filename,
        "status": job.status,
        "created_at": job.created_at,
        "result": job.result,
        "error": job.error
    }


@app.get("/api/jobs/{job_id}/markdown")
async def get_job_markdown(job_id: str):
    """Get extraction results as markdown."""
    job_data = extraction_jobs.get(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_data["job"]
    
    if job.status != "completed" or not job.result:
        raise HTTPException(status_code=400, detail="Extraction not complete")
    
    # Reconstruct document from dict
    from src.schemas import ExtractedDocument
    doc = ExtractedDocument(**job.result)
    
    return {"markdown": to_markdown(doc)}


@app.get("/api/jobs/{job_id}/summary")
async def get_job_summary(job_id: str):
    """Get extraction results as advisor summary."""
    job_data = extraction_jobs.get(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_data["job"]
    
    if job.status != "completed" or not job.result:
        raise HTTPException(status_code=400, detail="Extraction not complete")
    
    from src.schemas import ExtractedDocument
    doc = ExtractedDocument(**job.result)
    
    return {"summary": to_advisor_summary(doc)}


# Demo endpoint that returns pre-populated data
@app.post("/api/demo")
async def demo_extraction():
    """Run a demo extraction with sample data (no API key required)."""
    from demo import create_sample_extraction
    
    doc = create_sample_extraction()
    
    return {
        "id": "demo",
        "filename": "sample_will.txt",
        "status": "completed",
        "result": to_dict(doc)
    }


# Mount static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
