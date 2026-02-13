# API Examples

Complete examples for all API endpoints with curl and Python requests.

## Table of Contents
1. [Health Check](#health-check)
2. [Job Management](#job-management)
3. [Resume Upload](#resume-upload)
4. [Screening](#screening)
5. [Results](#results)
6. [Semantic Search](#semantic-search)
7. [Statistics](#statistics)

---

## Health Check

### Check System Health

**Curl:**
```bash
curl http://localhost:8000/health
```

**Python:**
```python
import requests
response = requests.get("http://localhost:8000/health")
print(response.json())
```

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "postgresql": "healthy",
    "redis": "healthy",
    "qdrant": "healthy"
  },
  "timestamp": "2024-02-13T10:30:00.000Z"
}
```

---

## Job Management

### Create a Job

**Curl:**
```bash
curl -X POST "http://localhost:8000/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Python Developer",
    "description": "We are looking for an experienced Python developer with 5+ years of experience. Must have expertise in FastAPI, PostgreSQL, and Docker.",
    "requirements": "Python, FastAPI, PostgreSQL, Docker, REST APIs, AWS"
  }'
```

**Python:**
```python
import requests

job_data = {
    "title": "Senior Python Developer",
    "description": "We are looking for an experienced Python developer...",
    "requirements": "Python, FastAPI, PostgreSQL, Docker, REST APIs, AWS"
}

response = requests.post("http://localhost:8000/jobs", json=job_data)
job = response.json()
print(f"Created job: {job['id']}")
```

**Response:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Senior Python Developer",
  "description": "We are looking for an experienced Python developer...",
  "requirements": "Python, FastAPI, PostgreSQL, Docker, REST APIs, AWS",
  "created_at": "2024-02-13T10:30:00.000Z",
  "updated_at": "2024-02-13T10:30:00.000Z"
}
```

### List All Jobs

**Curl:**
```bash
curl "http://localhost:8000/jobs?skip=0&limit=10"
```

**Python:**
```python
response = requests.get("http://localhost:8000/jobs", params={"skip": 0, "limit": 10})
jobs = response.json()
for job in jobs:
    print(f"{job['title']}: {job['id']}")
```

### Get Specific Job

**Curl:**
```bash
curl "http://localhost:8000/jobs/123e4567-e89b-12d3-a456-426614174000"
```

**Python:**
```python
job_id = "123e4567-e89b-12d3-a456-426614174000"
response = requests.get(f"http://localhost:8000/jobs/{job_id}")
job = response.json()
print(job)
```

---

## Resume Upload

### Upload PDF Resume

**Curl:**
```bash
curl -X POST "http://localhost:8000/resumes/upload" \
  -F "file=@john_doe_resume.pdf"
```

**Python:**
```python
with open("john_doe_resume.pdf", "rb") as f:
    files = {"file": ("john_doe_resume.pdf", f, "application/pdf")}
    response = requests.post("http://localhost:8000/resumes/upload", files=files)
    resume = response.json()
    print(f"Uploaded resume: {resume['id']}")
    print(f"Candidate: {resume['candidate_id']}")
```

**Response:**
```json
{
  "id": "456e7890-e89b-12d3-a456-426614174001",
  "candidate_id": "789e0123-e89b-12d3-a456-426614174002",
  "file_name": "john_doe_resume.pdf",
  "created_at": "2024-02-13T10:31:00.000Z"
}
```

### Upload DOCX Resume

**Curl:**
```bash
curl -X POST "http://localhost:8000/resumes/upload" \
  -F "file=@jane_smith_resume.docx"
```

**Python:**
```python
with open("jane_smith_resume.docx", "rb") as f:
    files = {"file": ("jane_smith_resume.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    response = requests.post("http://localhost:8000/resumes/upload", files=files)
    resume = response.json()
```

### Upload TXT Resume

**Curl:**
```bash
curl -X POST "http://localhost:8000/resumes/upload" \
  -F "file=@resume.txt"
```

**Python:**
```python
with open("resume.txt", "rb") as f:
    files = {"file": ("resume.txt", f, "text/plain")}
    response = requests.post("http://localhost:8000/resumes/upload", files=files)
```

---

## Screening

### Screen All Resumes Against a Job

**Curl:**
```bash
curl -X POST "http://localhost:8000/screening/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "idempotency_key": "screening-2024-02-13-001"
  }'
```

**Python:**
```python
screening_request = {
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "idempotency_key": "screening-2024-02-13-001"
}

response = requests.post("http://localhost:8000/screening/screen", json=screening_request)
request = response.json()
print(f"Screening request ID: {request['id']}")
print(f"Status: {request['status']}")
```

**Response:**
```json
{
  "id": "abc12345-e89b-12d3-a456-426614174003",
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "created_at": "2024-02-13T10:32:00.000Z",
  "completed_at": "2024-02-13T10:32:05.000Z"
}
```

### Screen Specific Resumes

**Curl:**
```bash
curl -X POST "http://localhost:8000/screening/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "resume_ids": [
      "456e7890-e89b-12d3-a456-426614174001",
      "456e7890-e89b-12d3-a456-426614174002"
    ],
    "idempotency_key": "screening-2024-02-13-002"
  }'
```

**Python:**
```python
screening_request = {
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "resume_ids": [
        "456e7890-e89b-12d3-a456-426614174001",
        "456e7890-e89b-12d3-a456-426614174002"
    ],
    "idempotency_key": "screening-2024-02-13-002"
}

response = requests.post("http://localhost:8000/screening/screen", json=screening_request)
```

---

## Results

### Get Screening Results

**Curl:**
```bash
curl "http://localhost:8000/screening/results/abc12345-e89b-12d3-a456-426614174003"
```

**Python:**
```python
request_id = "abc12345-e89b-12d3-a456-426614174003"
response = requests.get(f"http://localhost:8000/screening/results/{request_id}")
results = response.json()

print(f"Total candidates: {results['total_candidates']}")
print(f"Status: {results['status']}")

for idx, result in enumerate(results['results'], 1):
    candidate = result['candidate']
    scores = result['scores']
    print(f"\n{idx}. {candidate['name']} - Score: {scores['overall']}")
```

**Response:**
```json
{
  "request_id": "abc12345-e89b-12d3-a456-426614174003",
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "total_candidates": 3,
  "results": [
    {
      "id": "result-001",
      "candidate": {
        "id": "789e0123-e89b-12d3-a456-426614174002",
        "name": "John Doe",
        "email": "john.doe@email.com",
        "phone": "+1-555-0100"
      },
      "resume_id": "456e7890-e89b-12d3-a456-426614174001",
      "scores": {
        "overall": 87.5,
        "technical": 92.0,
        "experience": 85.0,
        "education": 80.0,
        "skills_match": 90.0
      },
      "strengths": "• Strong technical skill alignment with job requirements\n• Extensive professional experience demonstrated\n• Advanced educational qualifications",
      "weaknesses": "• Minor gaps in specific technical requirements\n• Could emphasize more recent experience",
      "reasoning": "The candidate received an overall score of 87.5/100 based on the following analysis:\n\nTechnical Skills (92.0/100): The candidate demonstrates 11 out of 12 key technical requirements from the job description. Strong alignment with the technical skill requirements.\n\nExperience (85.0/100): Extensive professional background demonstrated in the resume. The depth and relevance of experience strongly supports the job requirements.\n\nEducation (80.0/100): Strong educational qualifications that meet the position requirements.\n\nOverall Assessment: Highly recommended for the position based on the comprehensive analysis of technical skills, experience, and educational background.",
      "created_at": "2024-02-13T10:32:05.000Z"
    }
  ]
}
```

---

## Semantic Search

### Search for Candidates

**Curl:**
```bash
curl -X POST "http://localhost:8000/screening/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python developer with machine learning and AWS experience",
    "limit": 5
  }'
```

**Python:**
```python
search_request = {
    "query": "Python developer with machine learning and AWS experience",
    "limit": 5
}

response = requests.post("http://localhost:8000/screening/search", json=search_request)
results = response.json()

print(f"Query: {results['query']}")
print(f"Total results: {results['total_results']}")

for idx, result in enumerate(results['results'], 1):
    print(f"\n{idx}. Resume: {result['resume_id']}")
    print(f"   Similarity: {result['score']:.3f}")
    if 'candidate_name' in result['metadata']:
        print(f"   Candidate: {result['metadata']['candidate_name']}")
```

**Response:**
```json
{
  "query": "Python developer with machine learning and AWS experience",
  "total_results": 5,
  "results": [
    {
      "id": "vector-001",
      "score": 0.892,
      "resume_id": "456e7890-e89b-12d3-a456-426614174001",
      "metadata": {
        "candidate_id": "789e0123-e89b-12d3-a456-426614174002",
        "candidate_name": "John Doe",
        "file_name": "john_doe_resume.pdf"
      }
    },
    {
      "id": "vector-002",
      "score": 0.845,
      "resume_id": "456e7890-e89b-12d3-a456-426614174002",
      "metadata": {
        "candidate_id": "789e0123-e89b-12d3-a456-426614174003",
        "candidate_name": "Jane Smith",
        "file_name": "jane_smith_resume.pdf"
      }
    }
  ]
}
```

---

## Statistics

### Get System Statistics

**Curl:**
```bash
curl "http://localhost:8000/stats"
```

**Python:**
```python
response = requests.get("http://localhost:8000/stats")
stats = response.json()

print(f"Total Jobs: {stats['total_jobs']}")
print(f"Total Candidates: {stats['total_candidates']}")
print(f"Total Resumes: {stats['total_resumes']}")
print(f"Total Screenings: {stats['total_screening_requests']}")
print(f"Pending: {stats['pending_requests']}")
print(f"Completed: {stats['completed_requests']}")
```

**Response:**
```json
{
  "total_jobs": 5,
  "total_candidates": 12,
  "total_resumes": 15,
  "total_screening_requests": 8,
  "pending_requests": 0,
  "completed_requests": 8
}
```

---

## Complete Workflow Example

### Python Script

```python
import requests
import time

BASE_URL = "http://localhost:8000"

# 1. Create a job
job_data = {
    "title": "Senior Python Developer",
    "description": "Looking for Python developer with FastAPI experience",
    "requirements": "Python, FastAPI, PostgreSQL, Docker"
}
job = requests.post(f"{BASE_URL}/jobs", json=job_data).json()
print(f"Created job: {job['id']}")

# 2. Upload resume
with open("resume.pdf", "rb") as f:
    files = {"file": ("resume.pdf", f, "application/pdf")}
    resume = requests.post(f"{BASE_URL}/resumes/upload", files=files).json()
print(f"Uploaded resume: {resume['id']}")

# 3. Screen resume
screening_request = {
    "job_id": job['id'],
    "resume_ids": [resume['id']],
    "idempotency_key": f"screening-{int(time.time())}"
}
request = requests.post(f"{BASE_URL}/screening/screen", json=screening_request).json()
print(f"Screening request: {request['id']}")

# 4. Wait and get results
time.sleep(3)
results = requests.get(f"{BASE_URL}/screening/results/{request['id']}").json()

# 5. Display results
for result in results['results']:
    candidate = result['candidate']
    scores = result['scores']
    print(f"\nCandidate: {candidate['name']}")
    print(f"Overall Score: {scores['overall']}")
    print(f"Technical: {scores['technical']}")
    print(f"Experience: {scores['experience']}")
    print(f"Education: {scores['education']}")
    print(f"\nStrengths:\n{result['strengths']}")
    print(f"\nWeaknesses:\n{result['weaknesses']}")
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid file type. Allowed: .pdf, .docx, .doc, .txt"
}
```

### 404 Not Found
```json
{
  "detail": "Job not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Screening failed: Unable to process resume"
}
```

---

## Rate Limiting Considerations

For production, implement rate limiting:
- Per IP: 100 requests/minute
- Per endpoint: Varies by operation
- Bulk operations: Lower limits

---

## Best Practices

1. **Idempotency Keys**: Always use unique keys for screening requests
2. **File Validation**: Check file size and type before upload
3. **Error Handling**: Implement retry logic for transient failures
4. **Caching**: Results are cached for 2 hours
5. **Pagination**: Use skip/limit for large result sets
6. **Timeouts**: Set appropriate request timeouts (30s recommended)

---

## Testing with cURL

Run all examples:
```bash
# Health check
curl http://localhost:8000/health

# Create job
JOB_ID=$(curl -X POST "http://localhost:8000/jobs" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Job","description":"Test","requirements":"Python"}' \
  | jq -r '.id')

# Upload resume
RESUME_ID=$(curl -X POST "http://localhost:8000/resumes/upload" \
  -F "file=@resume.pdf" \
  | jq -r '.id')

# Screen
REQUEST_ID=$(curl -X POST "http://localhost:8000/screening/screen" \
  -H "Content-Type: application/json" \
  -d "{\"job_id\":\"$JOB_ID\",\"idempotency_key\":\"test-$(date +%s)\"}" \
  | jq -r '.id')

# Get results
curl "http://localhost:8000/screening/results/$REQUEST_ID"
```

---

For more examples, run:
```bash
python test_api.py
```
