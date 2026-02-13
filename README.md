# AI Resume Screening Tool (HR)

An advanced AI-powered resume screening system that uses semantic search, vector embeddings, and LLM analysis to match candidates with job descriptions.

## Features

- **Intelligent Resume Parsing**: Extract text and information from PDF, DOCX, and TXT files
- **Semantic Search**: Find similar candidates using vector embeddings (Qdrant)
- **AI-Powered Analysis**: Score candidates based on technical skills, experience, and education
- **Multi-Database Architecture**: PostgreSQL for data persistence, Redis for caching, Qdrant for vector search
- **Idempotency**: Prevent duplicate screening requests
- **Audit Trail**: Complete audit log of all operations
- **RESTful API**: Easy-to-use API endpoints with automatic documentation

## Architecture

```
┌─────────────────┐
│   FastAPI App   │
└────────┬────────┘
         │
    ┌────┴────┬─────────┬──────────┐
    │         │         │          │
┌───▼───┐ ┌──▼───┐ ┌───▼────┐ ┌──▼──────┐
│ PostgreSQL│ │ Redis  │ │ Qdrant  │ │ LLM API │
│(System DB)│ │(Cache) │ │(Vectors)│ │(Stub)   │
└───────────┘ └────────┘ └─────────┘ └─────────┘
```

### Technology Stack

- **PostgreSQL**: Stores jobs, candidates, resumes, screening requests/results, audit logs
- **Qdrant**: Vector database for semantic search using sentence embeddings
- **Redis**: Caching layer and idempotency key storage
- **FastAPI**: High-performance API framework
- **Sentence Transformers**: Generate embeddings for semantic search
- **Docker Compose**: Complete infrastructure orchestration

## Quick Start

### Prerequisites

- Docker and Docker Compose
- 4GB+ RAM available for containers

### Installation

1. Clone the repository:
```bash
cd Hr-screening-ai
```

2. Start the services:
```bash
docker-compose up -d
```

3. Wait for all services to be healthy (30-60 seconds):
```bash
docker-compose ps
```

4. Check health:
```bash
curl http://localhost:8000/health
```

### Access Points

- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379
- **Qdrant**: http://localhost:6333

## API Usage

### 1. Create a Job Posting

```bash
curl -X POST "http://localhost:8000/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Python Developer",
    "description": "Looking for an experienced Python developer with FastAPI and PostgreSQL experience. Must have 5+ years of experience.",
    "requirements": "Python, FastAPI, PostgreSQL, Docker, REST APIs"
  }'
```

Response:
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Senior Python Developer",
  "description": "Looking for an experienced Python developer...",
  "requirements": "Python, FastAPI, PostgreSQL, Docker, REST APIs",
  "created_at": "2024-02-13T10:30:00"
}
```

### 2. Upload Resumes

```bash
curl -X POST "http://localhost:8000/resumes/upload" \
  -F "file=@resume1.pdf"
```

Response:
```json
{
  "id": "456e7890-e89b-12d3-a456-426614174001",
  "candidate_id": "789e0123-e89b-12d3-a456-426614174002",
  "file_name": "resume1.pdf",
  "created_at": "2024-02-13T10:31:00"
}
```

### 3. Screen Resumes Against a Job

```bash
curl -X POST "http://localhost:8000/screening/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "idempotency_key": "unique-request-id-123"
  }'
```

This will screen ALL uploaded resumes against the job. To screen specific resumes:

```bash
curl -X POST "http://localhost:8000/screening/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "resume_ids": ["456e7890-e89b-12d3-a456-426614174001"],
    "idempotency_key": "unique-request-id-124"
  }'
```

### 4. Get Screening Results

```bash
curl "http://localhost:8000/screening/results/{request_id}"
```

Response:
```json
{
  "request_id": "abc-123",
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "total_candidates": 3,
  "results": [
    {
      "id": "result-1",
      "candidate": {
        "id": "candidate-1",
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+1234567890"
      },
      "resume_id": "resume-1",
      "scores": {
        "overall": 85.5,
        "technical": 90.0,
        "experience": 85.0,
        "education": 80.0,
        "skills_match": 87.5
      },
      "strengths": "• Strong technical skill alignment with job requirements\n• Extensive professional experience demonstrated\n• Solid educational foundation",
      "weaknesses": "• Minor gaps in specific technical requirements\n• Could emphasize more recent experience",
      "reasoning": "The candidate received an overall score of 85.5/100...",
      "created_at": "2024-02-13T10:32:00"
    }
  ]
}
```

### 5. Semantic Search for Candidates

```bash
curl -X POST "http://localhost:8000/screening/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python developer with machine learning experience",
    "limit": 5
  }'
```

### 6. Get Statistics

```bash
curl "http://localhost:8000/stats"
```

## Scoring System

Each candidate receives multiple scores (0-100):

- **Overall Score**: Weighted average of all scores
  - Technical Skills: 40%
  - Experience: 30%
  - Education: 30%

- **Technical Score**: Match between candidate skills and job requirements
- **Experience Score**: Based on years and relevance of experience
- **Education Score**: Academic qualifications
- **Skills Match Score**: Percentage of required skills present

## Idempotency

The system supports idempotency keys to prevent duplicate screening requests:

```bash
curl -X POST "http://localhost:8000/screening/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "...",
    "idempotency_key": "my-unique-key-123"
  }'
```

If you submit the same request with the same idempotency key within 24 hours, you'll get the same result without reprocessing.

## Caching

Results are cached in Redis for 2 hours to improve performance:
- Job data
- Screening results
- Idempotency keys (24 hours)

## Vector Search

Resumes are automatically embedded and stored in Qdrant using the `sentence-transformers/all-MiniLM-L6-v2` model (384 dimensions). This enables:
- Semantic similarity search
- Finding candidates similar to a job description
- Ranking by relevance

## LLM Integration

The system includes a stubbable LLM client that:
- **Development Mode**: Uses keyword matching and heuristics
- **Production Mode**: Can integrate with real LLM APIs (OpenAI, Anthropic, etc.)

To use a real LLM, update the environment variables:
```env
LLM_API_KEY=your-api-key
LLM_API_URL=https://api.openai.com/v1
ENVIRONMENT=production
```

## Database Schema

### Jobs
- id, title, description, requirements, timestamps

### Candidates
- id, name, email, phone, timestamps

### Resumes
- id, candidate_id, file_name, file_path, raw_text, timestamps

### Screening Requests
- id, job_id, status, idempotency_key, timestamps

### Screening Results
- id, request_id, resume_id, candidate_id, job_id
- Scores: overall, technical, experience, education, skills_match
- strengths, weaknesses, reasoning, metadata

### Audit Logs
- id, entity_type, entity_id, action, user_id, changes, timestamp

## Development

### Local Development (without Docker)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment:
```bash
cp .env.example .env
# Edit .env with your database URLs
```

3. Start services manually:
```bash
# PostgreSQL
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=hr_password postgres:15

# Redis
docker run -d -p 6379:6379 redis:7-alpine

# Qdrant
docker run -d -p 6333:6333 qdrant/qdrant
```

4. Run the application:
```bash
uvicorn app.main:app --reload
```

### Running Tests

```bash
pytest
```

## Monitoring

### Check Service Health

```bash
curl http://localhost:8000/health
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f postgres
docker-compose logs -f redis
docker-compose logs -f qdrant
```

### Database Access

```bash
# PostgreSQL
docker-compose exec postgres psql -U hr_user -d hr_screening

# Redis
docker-compose exec redis redis-cli
```

## Troubleshooting

### Services not starting

```bash
docker-compose down -v
docker-compose up -d
```

### Database connection errors

Check that PostgreSQL is healthy:
```bash
docker-compose ps postgres
```

### Vector search not working

Verify Qdrant is running:
```bash
curl http://localhost:6333/health
```

### Clear all data and restart

```bash
docker-compose down -v
docker-compose up -d
```

## Production Deployment

1. Update environment variables in `.env`
2. Use production-grade secrets management
3. Enable authentication/authorization
4. Set up monitoring (Prometheus, Grafana)
5. Configure backups for PostgreSQL
6. Use managed services (AWS RDS, Redis, etc.)
7. Add rate limiting
8. Enable HTTPS

## API Documentation

Full interactive API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

MIT

## Support

For issues and questions, please open a GitHub issue.
