# Architecture Documentation

## System Overview

The AI Resume Screening Tool is a microservices-based application that uses multiple databases and AI technologies to automate resume screening.

## Components

### 1. FastAPI Application (Port 8000)
- **Purpose**: REST API server
- **Framework**: FastAPI (Python)
- **Features**:
  - Resume upload and parsing
  - Job management
  - Screening orchestration
  - Results retrieval
  - Semantic search

### 2. PostgreSQL (Port 5432)
- **Purpose**: System of record
- **Schema**:
  - `jobs`: Job postings
  - `candidates`: Candidate information
  - `resumes`: Resume files and text
  - `screening_requests`: Screening operations
  - `screening_results`: Analysis results
  - `audit_logs`: System audit trail

### 3. Qdrant (Ports 6333, 6334)
- **Purpose**: Vector database for semantic search
- **Features**:
  - Stores resume embeddings
  - Enables similarity search
  - Uses cosine similarity
- **Model**: sentence-transformers/all-MiniLM-L6-v2 (384 dimensions)

### 4. Redis (Port 6379)
- **Purpose**: Caching and idempotency
- **Use Cases**:
  - Cache screening results (2 hours)
  - Store idempotency keys (24 hours)
  - Cache job data (1 hour)
  - Distributed locking

## Data Flow

### Resume Upload Flow
```
1. Client uploads PDF/DOCX/TXT
   ↓
2. API saves file to /uploads
   ↓
3. ResumeParser extracts text
   ↓
4. Create/update Candidate in PostgreSQL
   ↓
5. Create Resume record in PostgreSQL
   ↓
6. Generate embedding and store in Qdrant
   ↓
7. Return resume ID
```

### Screening Flow
```
1. Client submits screening request
   ↓
2. Check idempotency key in Redis
   ↓
3. Create ScreeningRequest in PostgreSQL
   ↓
4. For each resume:
   a. Check cache in Redis
   b. Parse resume sections
   c. Call LLM for analysis
   d. Create ScreeningResult in PostgreSQL
   e. Cache result in Redis
   ↓
5. Update request status to "completed"
   ↓
6. Return request ID
```

### Semantic Search Flow
```
1. Client sends job description
   ↓
2. Generate embedding from text
   ↓
3. Query Qdrant for similar vectors
   ↓
4. Return ranked results with similarity scores
```

## Key Design Decisions

### 1. Why PostgreSQL?
- ACID compliance for critical data
- Relational integrity between entities
- Powerful querying and indexing
- Proven reliability

### 2. Why Qdrant?
- Purpose-built for vector search
- High performance
- Easy Docker deployment
- REST and gRPC APIs
- Efficient storage

### 3. Why Redis?
- Sub-millisecond latency
- Idempotency protection
- Reduces database load
- Simple key-value interface
- Automatic expiration (TTL)

### 4. Why Stubbable LLM?
- Development without API costs
- Controlled testing
- Easy to switch to real LLM
- Demonstrates data flow
- Deterministic results for testing

## Scoring Algorithm

The stub LLM uses a heuristic-based approach:

### Technical Score
```python
keywords = extract_keywords(job_description)
matched = count_keywords_in_resume(resume_text, keywords)
technical_score = (matched / total_keywords) * 100
```

### Experience Score
```python
years_mentioned = count_years_in_experience(resume)
word_count = len(experience_section.split())
experience_score = min(100, 50 + (years * 5) + (word_count / 20))
```

### Education Score
```python
if 'phd' in education: score = 100
elif 'master' in education: score = 90
elif 'bachelor' in education: score = 80
else: score = 60
```

### Overall Score
```python
overall = (technical * 0.4) + (experience * 0.3) + (education * 0.3)
```

## Caching Strategy

### Cache Keys
- `job:{job_id}` - Job details (1 hour)
- `screening:{job_id}:{resume_id}` - Screening results (2 hours)
- `idempotency:{key}` - Request tracking (24 hours)

### Cache Invalidation
- Manual: Delete specific keys when data changes
- Automatic: TTL expires old data
- Pattern: Cache-aside pattern (lazy loading)

## Idempotency

Prevents duplicate processing:
1. Client provides `idempotency_key`
2. System checks Redis for key
3. If found, return existing result
4. If not found, process and store result
5. Key expires after 24 hours

## Security Considerations

### Current Implementation (Development)
- No authentication
- No authorization
- Open CORS
- Local file storage

### Production Recommendations
- Add JWT/API key authentication
- Implement role-based access control
- Restrict CORS to specific origins
- Use object storage (S3) for files
- Enable HTTPS/TLS
- Add rate limiting
- Implement request signing
- Encrypt sensitive data
- Add audit logging enhancements

## Scalability

### Horizontal Scaling
- API: Multiple replicas behind load balancer
- PostgreSQL: Read replicas, connection pooling
- Redis: Redis Cluster or Sentinel
- Qdrant: Horizontal scaling with sharding

### Vertical Scaling
- Increase container resources
- Optimize database queries
- Add indexes
- Tune connection pools

### Performance Optimizations
- Batch resume processing
- Async processing with Celery
- CDN for static files
- Query optimization
- Connection pooling
- Caching strategies

## Monitoring

### Metrics to Track
- API response times
- Database query performance
- Cache hit rates
- Vector search latency
- Upload success/failure rates
- Screening completion times
- Error rates by endpoint

### Recommended Tools
- Prometheus + Grafana
- ELK Stack (logs)
- Sentry (error tracking)
- APM tools (New Relic, DataDog)

## Error Handling

### Retry Strategy
- Transient failures: 3 retries with exponential backoff
- Database deadlocks: Automatic retry
- External API failures: Fallback to stub

### Circuit Breaker
- Protect against cascading failures
- Open circuit after N failures
- Half-open for testing recovery

## Testing Strategy

### Unit Tests
- Individual functions
- Business logic
- Scoring algorithms

### Integration Tests
- Database operations
- Cache operations
- Vector store operations

### End-to-End Tests
- Complete workflows
- API endpoints
- Multi-service interactions

### Load Tests
- Concurrent users
- Bulk operations
- Stress testing

## Deployment

### Docker Compose (Development)
```bash
docker-compose up -d
```

### Kubernetes (Production)
- Separate deployments for each service
- ConfigMaps for configuration
- Secrets for sensitive data
- Persistent volumes for data
- Horizontal pod autoscaling
- Health checks and readiness probes

### CI/CD Pipeline
1. Code commit
2. Run tests
3. Build Docker images
4. Push to registry
5. Deploy to staging
6. Run integration tests
7. Deploy to production

## Database Migrations

Using Alembic:
```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Backup Strategy

### PostgreSQL
- Daily full backups
- WAL archiving for point-in-time recovery
- Test restore procedures

### Qdrant
- Snapshot backups
- Store in object storage
- Version control

### Uploaded Files
- Sync to object storage
- Versioning enabled
- Cross-region replication

## Cost Optimization

### Development
- Use stub LLM (no API costs)
- Small resource allocations
- Local Docker Compose

### Production
- Right-size instances
- Use reserved instances
- Implement caching
- Batch processing
- Auto-scaling based on demand
- Archive old data

## Future Enhancements

1. **Real-time Processing**: WebSocket for live updates
2. **Bulk Upload**: Process multiple resumes at once
3. **Advanced Filtering**: Filter by score ranges, skills, etc.
4. **Email Integration**: Send results via email
5. **Scheduled Screening**: Cron jobs for periodic screening
6. **Analytics Dashboard**: Visualize screening metrics
7. **Multi-language Support**: Support non-English resumes
8. **Video Analysis**: Parse video resumes
9. **Interview Scheduling**: Integrate with calendar systems
10. **Candidate Portal**: Allow candidates to apply directly
