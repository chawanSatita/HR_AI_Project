@echo off
echo ==========================================
echo   AI Resume Screening Tool - Startup
echo ==========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo X Docker is not running. Please start Docker and try again.
    exit /b 1
)

echo √ Docker is running
echo.

REM Stop any existing containers
echo Stopping existing containers...
docker-compose down

echo.
echo Starting services...
echo   - PostgreSQL (Database)
echo   - Redis (Cache)
echo   - Qdrant (Vector DB)
echo   - HR Screening API
echo.

REM Start services
docker-compose up -d

echo.
echo Waiting for services to be healthy...
timeout /t 10 /nobreak >nul

REM Check health
echo.
echo Checking service health...

curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ! API may still be starting up...
) else (
    echo √ API is healthy
)

echo.
echo ==========================================
echo   Services Started Successfully!
echo ==========================================
echo.
echo Access Points:
echo   - API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - Health Check: http://localhost:8000/health
echo.
echo Useful Commands:
echo   - View logs: docker-compose logs -f
echo   - Stop services: docker-compose down
echo   - Run tests: python test_api.py
echo.
echo ==========================================
pause
