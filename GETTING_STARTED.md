# Getting Started Guide

Complete step-by-step guide to get the AI Resume Screening Tool up and running.

## Prerequisites

Before you begin, ensure you have:

- **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux)
- **Docker Compose** (usually included with Docker Desktop)
- **4GB+ RAM** available for containers
- **Internet connection** (for downloading Docker images)

### Check Prerequisites

```bash
# Check Docker
docker --version
# Should show: Docker version 20.x.x or higher

# Check Docker Compose
docker-compose --version
# Should show: docker-compose version 1.29.x or higher

# Check Docker is running
docker ps
# Should list running containers (or show empty list)
```

---

## Installation Steps

### Step 1: Get the Project

The project is already in:
```
c:\Users\USER\Desktop\aura project\Hr-screening-ai\
```

### Step 2: Navigate to Project Directory

```bash
cd "c:\Users\USER\Desktop\aura project\Hr-screening-ai"
```

### Step 3: Review Configuration (Optional)

Check the environment configuration:
```bash
# Windows
type .env.example

# Linux/Mac
cat .env.example
```

The defaults work fine for development. No changes needed!

### Step 4: Start the Services

**Option A: Using the startup script (Recommended)**

Windows:
```bash
start.bat
```

Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

**Option B: Using Docker Compose directly**

```bash
docker-compose up -d
```

### Step 5: Wait for Services to Start

This takes about 30-60 seconds. The system will:
1. Download Docker images (first time only)
2. Start PostgreSQL
3. Start Redis
4. Start Qdrant
5. Initialize database schema
6. Start the API application

### Step 6: Verify Installation

Check that all services are healthy:

```bash
docker-compose ps
```

You should see 4 services running:
- hr_postgres
- hr_redis
- hr_qdrant
- hr_screening_app

Check the API health:
```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "healthy",
  "services": {
    "postgresql": "healthy",
    "redis": "healthy",
    "qdrant": "healthy"
  }
}
```

---

## First API Call

### Test the API

Open your browser and visit:
```
http://localhost:8000/docs
```

You'll see the interactive API documentation (Swagger UI).

### Create Your First Job

**Using curl:**
```bash
curl -X POST "http://localhost:8000/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python Developer",
    "description": "Looking for Python developer with 3+ years experience",
    "requirements": "Python, FastAPI, PostgreSQL"
  }'
```

**Using the browser:**
1. Go to http://localhost:8000/docs
2. Click on "POST /jobs"
3. Click "Try it out"
4. Enter job details
5. Click "Execute"

---

## Running the Test Script

The project includes a comprehensive test script that demonstrates all features.

### Install Python Dependencies (if testing locally)

```bash
pip install requests
```

### Run the Test

```bash
python test_api.py
```

This will:
1. ✅ Check system health
2. ✅ Create a test job
3. ✅ Upload 3 sample resumes
4. ✅ Screen all resumes
5. ✅ Display ranked results
6. ✅ Perform semantic search
7. ✅ Show system statistics

### Expected Output

```
==========================================
  HR SCREENING AI - API TEST
==========================================

============================================================
  1. Health Check
============================================================

Status: 200
{
  "status": "healthy",
  "services": {
    "postgresql": "healthy",
    "redis": "healthy",
    "qdrant": "healthy"
  }
}

...

============================================================
  5. Get Screening Results
============================================================

Total Candidates: 3
Status: completed

Candidate Rankings:

1. John Doe (john.doe@email.com)
   Overall Score: 87.5/100
   Technical: 92.0 | Experience: 85.0 | Education: 80.0
   Skills Match: 90.0%

   Strengths:
   • Strong technical skill alignment
   • Extensive professional experience
   • Advanced educational qualifications

...
```

---

## Using the API

### Interactive Documentation

The easiest way to explore the API:

1. Open http://localhost:8000/docs
2. Browse available endpoints
3. Try them interactively
4. See request/response examples

### Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check system health |
| `/jobs` | POST | Create job posting |
| `/jobs` | GET | List all jobs |
| `/resumes/upload` | POST | Upload resume |
| `/screening/screen` | POST | Screen resumes |
| `/screening/results/{id}` | GET | Get results |
| `/screening/search` | POST | Semantic search |
| `/stats` | GET | System statistics |

### Common Workflows

#### Workflow 1: Screen a Single Resume

```python
import requests

# 1. Create job
job = requests.post("http://localhost:8000/jobs", json={
    "title": "Python Developer",
    "description": "Python with FastAPI",
    "requirements": "Python, FastAPI"
}).json()

# 2. Upload resume
with open("resume.pdf", "rb") as f:
    resume = requests.post(
        "http://localhost:8000/resumes/upload",
        files={"file": f}
    ).json()

# 3. Screen
screening = requests.post("http://localhost:8000/screening/screen", json={
    "job_id": job["id"],
    "resume_ids": [resume["id"]]
}).json()

# 4. Get results
results = requests.get(
    f"http://localhost:8000/screening/results/{screening['id']}"
).json()

print(results)
```

#### Workflow 2: Find Best Candidates

```python
# Upload multiple resumes
resume_ids = []
for file_path in ["resume1.pdf", "resume2.pdf", "resume3.pdf"]:
    with open(file_path, "rb") as f:
        resume = requests.post(
            "http://localhost:8000/resumes/upload",
            files={"file": f}
        ).json()
        resume_ids.append(resume["id"])

# Screen all
screening = requests.post("http://localhost:8000/screening/screen", json={
    "job_id": job["id"],
    "resume_ids": resume_ids
}).json()

# Get ranked results
results = requests.get(
    f"http://localhost:8000/screening/results/{screening['id']}"
).json()

# Results are sorted by overall_score (highest first)
for result in results["results"][:3]:  # Top 3
    print(f"{result['candidate']['name']}: {result['scores']['overall']}")
```

---

## Viewing Logs

### View All Logs
```bash
docker-compose logs -f
```

### View Specific Service
```bash
# API logs
docker-compose logs -f app

# Database logs
docker-compose logs -f postgres

# Cache logs
docker-compose logs -f redis

# Vector DB logs
docker-compose logs -f qdrant
```

### View Last 100 Lines
```bash
docker-compose logs --tail=100 app
```

---

## Accessing Databases

### PostgreSQL

```bash
# Connect to database
docker-compose exec postgres psql -U hr_user -d hr_screening

# List tables
\dt

# Query jobs
SELECT * FROM jobs;

# Exit
\q
```

### Redis

```bash
# Connect to Redis
docker-compose exec redis redis-cli

# List all keys
KEYS *

# Get a value
GET job:some-uuid

# Exit
exit
```

### Qdrant

```bash
# Check collection info
curl http://localhost:6333/collections/resumes

# Browse UI
# Open http://localhost:6333/dashboard in browser
```

---

## Stopping the System

### Stop All Services
```bash
docker-compose down
```

### Stop and Remove Data
```bash
docker-compose down -v
```

This removes all volumes (databases will be reset).

---

## Troubleshooting

### Problem: Services won't start

**Solution:**
```bash
# Stop everything
docker-compose down -v

# Restart
docker-compose up -d

# Check logs
docker-compose logs -f
```

### Problem: Port already in use

**Solution:**
```bash
# Check what's using the port
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000

# Kill the process or change the port in docker-compose.yml
```

### Problem: Out of memory

**Solution:**
- Close other applications
- Increase Docker memory limit (Docker Desktop settings)
- Reduce container resources in docker-compose.yml

### Problem: API returns 500 errors

**Solution:**
```bash
# Check API logs
docker-compose logs app

# Restart API
docker-compose restart app

# Check database connection
docker-compose exec postgres pg_isready
```

### Problem: Can't upload resume

**Solution:**
- Check file size (<10MB recommended)
- Verify file type (.pdf, .docx, .txt)
- Check disk space
- View logs: `docker-compose logs app`

---

## Next Steps

### 1. Explore the API
- Visit http://localhost:8000/docs
- Try different endpoints
- Upload your own resumes

### 2. Read the Documentation
- [README.md](README.md) - User guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - Technical details
- [API_EXAMPLES.md](API_EXAMPLES.md) - API examples
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Overview

### 3. Customize
- Modify scoring algorithm in [llm_client.py](app/llm_client.py)
- Add new endpoints in [main.py](app/main.py)
- Adjust database schema in [models.py](app/models.py)

### 4. Integrate with Real LLM
- Get API key from OpenAI/Anthropic
- Update `.env` file
- Modify [llm_client.py](app/llm_client.py)

### 5. Deploy to Production
- Set up on AWS/GCP/Azure
- Use managed databases
- Enable authentication
- Set up monitoring
- Configure backups

---

## Quick Reference

### Start System
```bash
docker-compose up -d
```

### Stop System
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f
```

### Check Health
```bash
curl http://localhost:8000/health
```

### Run Tests
```bash
python test_api.py
```

### Access Documentation
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Connect to Services
- API: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Qdrant: http://localhost:6333

---

## Getting Help

### Check Documentation
- All `.md` files in the project
- Interactive API docs at /docs

### View Logs
```bash
docker-compose logs -f app
```

### Common Commands
```bash
# Restart everything
docker-compose restart

# Rebuild containers
docker-compose up -d --build

# Remove everything and start fresh
docker-compose down -v
docker-compose up -d
```

---

## Success Checklist

- [ ] Docker is installed and running
- [ ] All services start successfully
- [ ] Health check returns "healthy"
- [ ] Can access http://localhost:8000/docs
- [ ] Can create a job via API
- [ ] Can upload a resume
- [ ] Can run screening
- [ ] Can view results
- [ ] test_api.py runs successfully

If all checkboxes are ticked, you're ready to go! 🎉

---

## Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Review documentation
3. Try restarting: `docker-compose restart`
4. Reset everything: `docker-compose down -v && docker-compose up -d`

---

Happy screening! 🚀
