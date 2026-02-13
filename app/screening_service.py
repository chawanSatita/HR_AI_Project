from sqlalchemy.orm import Session
from typing import List, Dict, Any
import uuid
from datetime import datetime

from app.models import (
    Job, Candidate, Resume, ScreeningRequest, ScreeningResult, AuditLog
)
from app.resume_parser import ResumeParser
from app.vector_store import get_vector_store
from app.cache import get_cache
from app.llm_client import get_llm_client


class ScreeningService:
    """Service for resume screening operations"""

    def __init__(self):
        self.parser = ResumeParser()
        self.vector_store = get_vector_store()
        self.cache = get_cache()
        self.llm_client = get_llm_client()

    async def create_job(self, db: Session, title: str, description: str, requirements: str = None) -> Job:
        """Create a new job posting"""
        job = Job(
            title=title,
            description=description,
            requirements=requirements
        )
        db.add(job)
        db.commit()
        db.refresh(job)

        # Audit log
        self._create_audit_log(db, "job", job.id, "create")

        # Cache job data
        self.cache.set(f"job:{job.id}", {
            "id": str(job.id),
            "title": job.title,
            "description": job.description
        })

        return job

    async def upload_resume(
        self,
        db: Session,
        file_path: str,
        file_name: str
    ) -> tuple[Candidate, Resume]:
        """Upload and parse resume"""
        # Parse resume
        parsed = self.parser.parse_resume(file_path)

        # Create or get candidate
        contact_info = parsed['contact_info']
        candidate = None

        if contact_info['email']:
            candidate = db.query(Candidate).filter(
                Candidate.email == contact_info['email']
            ).first()

        if not candidate:
            candidate = Candidate(
                name=contact_info['name'],
                email=contact_info['email'],
                phone=contact_info['phone']
            )
            db.add(candidate)
            db.commit()
            db.refresh(candidate)

        # Create resume record
        resume = Resume(
            candidate_id=candidate.id,
            file_name=file_name,
            file_path=file_path,
            raw_text=parsed['raw_text']
        )
        db.add(resume)
        db.commit()
        db.refresh(resume)

        # Add to vector store
        self.vector_store.add_resume(
            resume_id=str(resume.id),
            resume_text=parsed['raw_text'],
            metadata={
                "candidate_id": str(candidate.id),
                "candidate_name": candidate.name,
                "file_name": file_name,
                **parsed['sections']
            }
        )

        # Audit log
        self._create_audit_log(db, "resume", resume.id, "upload")

        return candidate, resume

    async def screen_resumes(
        self,
        db: Session,
        job_id: uuid.UUID,
        resume_ids: List[uuid.UUID] = None,
        idempotency_key: str = None
    ) -> ScreeningRequest:
        """Screen resumes against a job description"""
        # Check idempotency
        if idempotency_key:
            cached_result = self.cache.check_idempotency(idempotency_key)
            if cached_result:
                return db.query(ScreeningRequest).filter(
                    ScreeningRequest.id == cached_result
                ).first()

        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError("Job not found")

        # Create screening request
        request = ScreeningRequest(
            job_id=job_id,
            status="processing",
            idempotency_key=idempotency_key
        )
        db.add(request)
        db.commit()
        db.refresh(request)

        # Set idempotency
        if idempotency_key:
            self.cache.set_idempotency(idempotency_key, str(request.id))

        # Get resumes to screen
        query = db.query(Resume)
        if resume_ids:
            query = query.filter(Resume.id.in_(resume_ids))
        resumes = query.all()

        # Screen each resume
        for resume in resumes:
            await self._screen_single_resume(db, request, job, resume)

        # Update request status
        request.status = "completed"
        request.completed_at = datetime.utcnow()
        db.commit()

        # Audit log
        self._create_audit_log(db, "screening_request", request.id, "complete")

        return request

    async def _screen_single_resume(
        self,
        db: Session,
        request: ScreeningRequest,
        job: Job,
        resume: Resume
    ):
        """Screen a single resume"""
        # Check cache
        cache_key = f"screening:{job.id}:{resume.id}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        # Parse resume sections
        sections = self.parser.extract_sections(resume.raw_text)

        # Get LLM analysis
        analysis = await self.llm_client.generate_analysis(
            job_description=job.description,
            resume_text=resume.raw_text,
            resume_sections=sections
        )

        # Create screening result
        result = ScreeningResult(
            request_id=request.id,
            resume_id=resume.id,
            candidate_id=resume.candidate_id,
            job_id=job.id,
            overall_score=analysis['overall_score'],
            technical_score=analysis['technical_score'],
            experience_score=analysis['experience_score'],
            education_score=analysis['education_score'],
            skills_match_score=analysis['skills_match_score'],
            strengths=analysis['strengths'],
            weaknesses=analysis['weaknesses'],
            reasoning=analysis['reasoning'],
            metadata={
                "sections": sections,
                "word_count": len(resume.raw_text.split())
            }
        )
        db.add(result)
        db.commit()

        # Cache result
        self.cache.set(cache_key, str(result.id), ttl=7200)

        return result

    def get_screening_results(
        self,
        db: Session,
        request_id: uuid.UUID
    ) -> List[Dict[str, Any]]:
        """Get screening results for a request"""
        results = db.query(ScreeningResult).filter(
            ScreeningResult.request_id == request_id
        ).order_by(ScreeningResult.overall_score.desc()).all()

        return [
            {
                "id": str(result.id),
                "candidate": {
                    "id": str(result.candidate.id),
                    "name": result.candidate.name,
                    "email": result.candidate.email,
                    "phone": result.candidate.phone
                },
                "resume_id": str(result.resume_id),
                "scores": {
                    "overall": float(result.overall_score),
                    "technical": float(result.technical_score),
                    "experience": float(result.experience_score),
                    "education": float(result.education_score),
                    "skills_match": float(result.skills_match_score)
                },
                "strengths": result.strengths,
                "weaknesses": result.weaknesses,
                "reasoning": result.reasoning,
                "created_at": result.created_at.isoformat()
            }
            for result in results
        ]

    def search_similar_candidates(
        self,
        job_description: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Search for candidates using semantic search"""
        results = self.vector_store.search_similar_resumes(
            query_text=job_description,
            limit=limit
        )
        return results

    def _create_audit_log(
        self,
        db: Session,
        entity_type: str,
        entity_id: uuid.UUID,
        action: str,
        changes: Dict = None
    ):
        """Create audit log entry"""
        log = AuditLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            changes=changes
        )
        db.add(log)
        db.commit()
