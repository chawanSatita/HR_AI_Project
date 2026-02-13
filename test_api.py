#!/usr/bin/env python3
"""
Test script for HR Screening AI API
Demonstrates the complete workflow
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"


def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_health():
    """Test health endpoint"""
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    return response.status_code == 200


def create_job():
    """Create a test job"""
    print_section("2. Create Job")
    job_data = {
        "title": "Senior Python Developer",
        "description": """
        We are looking for an experienced Senior Python Developer to join our team.

        Requirements:
        - 5+ years of Python development experience
        - Strong knowledge of FastAPI, Django, or Flask
        - Experience with PostgreSQL and database design
        - Familiarity with Docker and containerization
        - Knowledge of REST API design
        - Experience with cloud platforms (AWS, GCP, or Azure)
        - Strong problem-solving skills
        - Excellent communication abilities

        Nice to have:
        - Machine learning experience
        - React or Vue.js knowledge
        - DevOps experience
        """,
        "requirements": "Python, FastAPI, PostgreSQL, Docker, REST APIs, AWS"
    }

    response = requests.post(f"{BASE_URL}/jobs", json=job_data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(json.dumps(result, indent=2))
    return result['id'] if response.status_code == 201 else None


def create_sample_resume(filename, content):
    """Create a sample resume file"""
    Path("test_resumes").mkdir(exist_ok=True)
    file_path = Path("test_resumes") / filename
    with open(file_path, 'w') as f:
        f.write(content)
    return file_path


def upload_resumes():
    """Upload test resumes"""
    print_section("3. Upload Resumes")

    # Create sample resumes
    resumes = [
        ("john_doe.txt", """
JOHN DOE
john.doe@email.com | +1-555-0100 | LinkedIn: linkedin.com/in/johndoe

PROFESSIONAL SUMMARY
Senior Python Developer with 7 years of experience building scalable web applications.
Expert in FastAPI, Django, and PostgreSQL. Strong DevOps background with AWS and Docker.

TECHNICAL SKILLS
- Languages: Python, JavaScript, SQL
- Frameworks: FastAPI, Django, Flask, React
- Databases: PostgreSQL, MongoDB, Redis
- Tools: Docker, Kubernetes, Git, CI/CD
- Cloud: AWS (EC2, S3, RDS, Lambda)

EXPERIENCE

Senior Python Developer | Tech Corp | 2020 - Present
- Designed and implemented RESTful APIs using FastAPI serving 1M+ requests/day
- Optimized PostgreSQL queries reducing response time by 60%
- Implemented CI/CD pipelines using GitHub Actions and Docker
- Led team of 4 developers in microservices migration

Python Developer | StartupXYZ | 2018 - 2020
- Built web applications using Django and PostgreSQL
- Developed REST APIs for mobile applications
- Implemented caching strategies with Redis
- Collaborated with frontend team using React

Junior Developer | WebSolutions | 2017 - 2018
- Maintained legacy Python applications
- Wrote unit tests and integration tests
- Fixed bugs and implemented new features

EDUCATION
Bachelor of Science in Computer Science
State University, 2017

CERTIFICATIONS
- AWS Certified Developer Associate
- Python Professional Certification
        """),

        ("jane_smith.txt", """
JANE SMITH
jane.smith@email.com | +1-555-0200

SUMMARY
Full-stack developer with 4 years of experience. Specializing in Python and JavaScript.
Background in data science and machine learning.

SKILLS
Python, JavaScript, Node.js, React, PostgreSQL, MongoDB, TensorFlow, scikit-learn, Docker

WORK EXPERIENCE

Full Stack Developer | Data Analytics Inc | 2021 - Present
- Developed data visualization dashboards using React and FastAPI
- Built machine learning models for predictive analytics
- Worked with PostgreSQL and MongoDB databases
- Deployed applications on AWS using Docker

Junior Developer | Tech Startup | 2020 - 2021
- Created web applications with Python Flask
- Implemented REST APIs
- Basic DevOps tasks

EDUCATION
Master of Science in Data Science | 2020
Bachelor of Science in Computer Science | 2019

PROJECTS
- Built recommendation system using Python and TensorFlow
- Created real-time analytics dashboard with WebSockets
        """),

        ("mike_johnson.txt", """
MIKE JOHNSON
mike.j@email.com | 555-1234

OBJECTIVE
Seeking software development position

EXPERIENCE

Developer | Small Company | 2022 - Present
- Web development
- Some Python coding
- Database work

Intern | Tech Company | 2021 - 2022
- Learned programming
- Helped with projects

EDUCATION
Bachelor's Degree in Information Technology, 2021

SKILLS
Python, Java, SQL, HTML, CSS
        """)
    ]

    resume_ids = []

    for filename, content in resumes:
        file_path = create_sample_resume(filename, content)

        with open(file_path, 'rb') as f:
            files = {'file': (filename, f, 'text/plain')}
            response = requests.post(f"{BASE_URL}/resumes/upload", files=files)

            if response.status_code == 201:
                result = response.json()
                resume_ids.append(result['id'])
                print(f"✓ Uploaded: {filename}")
                print(f"  Resume ID: {result['id']}")
                print(f"  Candidate ID: {result['candidate_id']}")
            else:
                print(f"✗ Failed to upload {filename}: {response.status_code}")

        time.sleep(0.5)  # Small delay between uploads

    return resume_ids


def screen_resumes(job_id):
    """Screen all resumes against the job"""
    print_section("4. Screen Resumes")

    screening_data = {
        "job_id": job_id,
        "idempotency_key": f"test-screening-{int(time.time())}"
    }

    response = requests.post(f"{BASE_URL}/screening/screen", json=screening_data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(json.dumps(result, indent=2))

    print("\nWaiting for screening to complete...")
    time.sleep(5)  # Wait for processing

    return result['id'] if response.status_code == 201 else None


def get_results(request_id):
    """Get screening results"""
    print_section("5. Get Screening Results")

    response = requests.get(f"{BASE_URL}/screening/results/{request_id}")
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        results = response.json()
        print(f"\nTotal Candidates: {results['total_candidates']}")
        print(f"Status: {results['status']}")
        print("\nCandidate Rankings:\n")

        for idx, result in enumerate(results['results'], 1):
            candidate = result['candidate']
            scores = result['scores']

            print(f"{idx}. {candidate['name']} ({candidate['email']})")
            print(f"   Overall Score: {scores['overall']:.1f}/100")
            print(f"   Technical: {scores['technical']:.1f} | Experience: {scores['experience']:.1f} | Education: {scores['education']:.1f}")
            print(f"   Skills Match: {scores['skills_match']:.1f}%")
            print(f"\n   Strengths:")
            for line in result['strengths'].split('\n'):
                if line.strip():
                    print(f"   {line}")
            print(f"\n   Weaknesses:")
            for line in result['weaknesses'].split('\n'):
                if line.strip():
                    print(f"   {line}")
            print(f"\n   Reasoning Summary:")
            reasoning_lines = result['reasoning'].split('\n')[:3]
            for line in reasoning_lines:
                if line.strip():
                    print(f"   {line.strip()}")
            print()
    else:
        print(f"Error: {response.text}")


def semantic_search():
    """Test semantic search"""
    print_section("6. Semantic Search")

    search_data = {
        "query": "Python developer with machine learning and AWS experience",
        "limit": 3
    }

    response = requests.post(f"{BASE_URL}/screening/search", json=search_data)
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        results = response.json()
        print(f"Query: {results['query']}")
        print(f"Total Results: {results['total_results']}\n")

        for idx, result in enumerate(results['results'], 1):
            print(f"{idx}. Resume ID: {result['resume_id']}")
            print(f"   Similarity Score: {result['score']:.3f}")
            if 'candidate_name' in result['metadata']:
                print(f"   Candidate: {result['metadata']['candidate_name']}")
            print()


def get_stats():
    """Get system statistics"""
    print_section("7. System Statistics")

    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))


def main():
    """Run the complete test workflow"""
    print("\n" + "="*60)
    print("  HR SCREENING AI - API TEST")
    print("="*60)

    try:
        # 1. Health check
        if not test_health():
            print("❌ Health check failed. Make sure the service is running.")
            return

        # 2. Create job
        job_id = create_job()
        if not job_id:
            print("❌ Failed to create job")
            return

        # 3. Upload resumes
        resume_ids = upload_resumes()
        if not resume_ids:
            print("❌ Failed to upload resumes")
            return

        # 4. Screen resumes
        request_id = screen_resumes(job_id)
        if not request_id:
            print("❌ Failed to start screening")
            return

        # 5. Get results
        get_results(request_id)

        # 6. Semantic search
        semantic_search()

        # 7. Get stats
        get_stats()

        print("\n" + "="*60)
        print("  ✓ All tests completed successfully!")
        print("="*60 + "\n")

    except requests.exceptions.ConnectionError:
        print("\n❌ Connection error. Make sure the API is running at http://localhost:8000")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
