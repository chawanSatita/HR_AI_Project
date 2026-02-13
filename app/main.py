from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import shutil
import uuid
from pathlib import Path
from datetime import datetime

from app.database import get_db, engine, Base
from app.config import get_settings
from app.schemas import (
    JobCreate, JobResponse, ResumeResponse, ScreeningRequestCreate,
    ScreeningRequestResponse, ScreeningResultsResponse, SemanticSearchRequest,
    HealthResponse
)
from app.screening_service import ScreeningService
from app.models import Job, ScreeningRequest
from app.cache import get_cache
from app.vector_store import get_vector_store

settings = get_settings()

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="AI Resume Screening Tool",
    description="Automated resume screening with semantic search and LLM analysis",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize screening service
screening_service = ScreeningService()

# Ensure upload directory exists
UPLOAD_DIR = Path("/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "message": "AI Resume Screening Tool",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    # Check services
    services_status = {}

    # Check PostgreSQL
    try:
        db = next(get_db())
        db.execute("SELECT 1")
        services_status["postgresql"] = "healthy"
    except Exception as e:
        services_status["postgresql"] = f"unhealthy: {str(e)}"

    # Check Redis
    try:
        cache = get_cache()
        cache.client.ping()
        services_status["redis"] = "healthy"
    except Exception as e:
        services_status["redis"] = f"unhealthy: {str(e)}"

    # Check Qdrant
    try:
        vector_store = get_vector_store()
        vector_store.get_collection_info()
        services_status["qdrant"] = "healthy"
    except Exception as e:
        services_status["qdrant"] = f"unhealthy: {str(e)}"

    overall_status = "healthy" if all(
        s == "healthy" for s in services_status.values()
    ) else "degraded"

    return HealthResponse(
        status=overall_status,
        services=services_status,
        timestamp=datetime.utcnow()
    )


@app.post("/jobs", response_model=JobResponse, status_code=status.HTTP_201_CREATED, tags=["Jobs"])
async def create_job(
    job: JobCreate,
    db: Session = Depends(get_db)
):
    """Create a new job posting"""
    created_job = await screening_service.create_job(
        db=db,
        title=job.title,
        description=job.description,
        requirements=job.requirements
    )
    return created_job


@app.get("/jobs", response_model=List[JobResponse], tags=["Jobs"])
async def list_jobs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all jobs"""
    jobs = db.query(Job).offset(skip).limit(limit).all()
    return jobs


@app.get("/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
async def get_job(
    job_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """Get a specific job"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.post("/resumes/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED, tags=["Resumes"])
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a resume file (PDF, DOCX, or TXT)"""
    # Validate file type
    allowed_extensions = ['.pdf', '.docx', '.doc', '.txt']
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )

    # Save file
    file_id = uuid.uuid4()
    file_path = UPLOAD_DIR / f"{file_id}{file_extension}"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Process resume
    try:
        candidate, resume = await screening_service.upload_resume(
            db=db,
            file_path=str(file_path),
            file_name=file.filename
        )
    except Exception as e:
        # Clean up file on error
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Failed to process resume: {str(e)}")

    return resume


@app.post("/screening/screen", response_model=ScreeningRequestResponse, status_code=status.HTTP_201_CREATED, tags=["Screening"])
async def screen_resumes(
    request: ScreeningRequestCreate,
    db: Session = Depends(get_db)
):
    """Screen resumes against a job description"""
    try:
        screening_request = await screening_service.screen_resumes(
            db=db,
            job_id=request.job_id,
            resume_ids=request.resume_ids,
            idempotency_key=request.idempotency_key
        )
        return screening_request
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Screening failed: {str(e)}")


@app.get("/screening/results/{request_id}", response_model=ScreeningResultsResponse, tags=["Screening"])
async def get_screening_results(
    request_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """Get screening results for a request"""
    # Get request
    request = db.query(ScreeningRequest).filter(
        ScreeningRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Screening request not found")

    # Get results
    results = screening_service.get_screening_results(db=db, request_id=request_id)

    return ScreeningResultsResponse(
        request_id=request.id,
        job_id=request.job_id,
        status=request.status,
        total_candidates=len(results),
        results=results
    )


@app.post("/screening/search", tags=["Screening"])
async def semantic_search(
    search_request: SemanticSearchRequest
):
    """Search for candidates using semantic search"""
    try:
        results = screening_service.search_similar_candidates(
            job_description=search_request.query,
            limit=search_request.limit
        )
        return {
            "query": search_request.query,
            "total_results": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.get("/stats", tags=["Statistics"])
async def get_statistics(db: Session = Depends(get_db)):
    """Get system statistics"""
    from app.models import Job, Candidate, Resume, ScreeningRequest

    stats = {
        "total_jobs": db.query(Job).count(),
        "total_candidates": db.query(Candidate).count(),
        "total_resumes": db.query(Resume).count(),
        "total_screening_requests": db.query(ScreeningRequest).count(),
        "pending_requests": db.query(ScreeningRequest).filter(
            ScreeningRequest.status == "pending"
        ).count(),
        "completed_requests": db.query(ScreeningRequest).filter(
            ScreeningRequest.status == "completed"
        ).count()
    }

    return stats


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
