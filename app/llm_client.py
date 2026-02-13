import httpx
from typing import Dict, Any, Optional
from app.config import get_settings

settings = get_settings()


class LLMClient:
    """Client for LLM API (stubbable for testing)"""

    def __init__(self):
        self.api_key = settings.llm_api_key
        self.api_url = settings.llm_api_url
        self.use_stub = settings.environment == "development" or self.api_key == "stub_api_key"

    async def generate_analysis(
        self,
        job_description: str,
        resume_text: str,
        resume_sections: Dict[str, str]
    ) -> Dict[str, Any]:
        """Generate candidate analysis using LLM or stub"""
        if self.use_stub:
            return self._stub_analysis(job_description, resume_text, resume_sections)

        # Real LLM integration would go here
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_url}/api/generate",
                    json={
                        "prompt": self._build_prompt(job_description, resume_text),
                        "max_tokens": 1000
                    },
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    timeout=30.0
                )
                response.raise_for_status()
                return self._parse_llm_response(response.json())
        except Exception:
            # Fallback to stub on error
            return self._stub_analysis(job_description, resume_text, resume_sections)

    def _build_prompt(self, job_description: str, resume_text: str) -> str:
        """Build prompt for LLM"""
        return f"""Analyze this candidate's resume against the job description.

Job Description:
{job_description}

Resume:
{resume_text}

Provide:
1. Overall match score (0-100)
2. Technical skills score (0-100)
3. Experience score (0-100)
4. Education score (0-100)
5. Top 3 strengths
6. Top 3 weaknesses
7. Detailed reasoning for the scores
"""

    def _stub_analysis(
        self,
        job_description: str,
        resume_text: str,
        resume_sections: Dict[str, str]
    ) -> Dict[str, Any]:
        """Generate stub analysis based on keyword matching and heuristics"""
        # Extract keywords from job description
        job_keywords = self._extract_keywords(job_description.lower())
        resume_lower = resume_text.lower()

        # Calculate skill match
        skills_matched = sum(1 for keyword in job_keywords if keyword in resume_lower)
        skills_match_ratio = skills_matched / len(job_keywords) if job_keywords else 0

        # Calculate scores with some variation
        technical_score = min(100, skills_match_ratio * 100 + 10)
        experience_score = self._estimate_experience_score(resume_sections.get('experience', ''))
        education_score = self._estimate_education_score(resume_sections.get('education', ''))
        overall_score = (technical_score * 0.4 + experience_score * 0.3 + education_score * 0.3)

        # Generate strengths and weaknesses
        strengths = self._generate_strengths(
            resume_sections,
            skills_matched,
            job_keywords
        )
        weaknesses = self._generate_weaknesses(
            resume_sections,
            job_keywords,
            skills_matched,
            len(job_keywords)
        )

        reasoning = self._generate_reasoning(
            overall_score,
            technical_score,
            experience_score,
            education_score,
            skills_matched,
            len(job_keywords)
        )

        return {
            "overall_score": round(overall_score, 2),
            "technical_score": round(technical_score, 2),
            "experience_score": round(experience_score, 2),
            "education_score": round(education_score, 2),
            "skills_match_score": round(skills_match_ratio * 100, 2),
            "strengths": strengths,
            "weaknesses": weaknesses,
            "reasoning": reasoning
        }

    def _extract_keywords(self, text: str) -> list:
        """Extract important keywords from text"""
        # Common tech keywords
        common_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue',
            'sql', 'nosql', 'mongodb', 'postgresql', 'mysql',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'agile', 'scrum', 'ci/cd', 'git', 'rest', 'api',
            'machine learning', 'ai', 'data science', 'analytics',
            'leadership', 'management', 'team', 'project'
        ]

        found_keywords = [kw for kw in common_keywords if kw in text]
        return found_keywords

    def _estimate_experience_score(self, experience_text: str) -> float:
        """Estimate experience score based on text length and keywords"""
        if not experience_text:
            return 50.0

        # Count years mentioned
        years = len([w for w in experience_text.lower().split() if 'year' in w])
        word_count = len(experience_text.split())

        score = min(100, 50 + (years * 5) + (word_count / 20))
        return score

    def _estimate_education_score(self, education_text: str) -> float:
        """Estimate education score based on degrees mentioned"""
        if not education_text:
            return 60.0

        education_lower = education_text.lower()
        score = 60.0

        if 'phd' in education_lower or 'doctorate' in education_lower:
            score = 100.0
        elif 'master' in education_lower or 'mba' in education_lower:
            score = 90.0
        elif 'bachelor' in education_lower or 'b.s' in education_lower or 'b.a' in education_lower:
            score = 80.0

        return score

    def _generate_strengths(
        self,
        sections: Dict[str, str],
        skills_matched: int,
        job_keywords: list
    ) -> str:
        """Generate strengths summary"""
        strengths = []

        if skills_matched > len(job_keywords) * 0.7:
            strengths.append("Strong technical skill alignment with job requirements")

        if len(sections.get('experience', '').split()) > 200:
            strengths.append("Extensive professional experience demonstrated")

        if 'master' in sections.get('education', '').lower() or 'phd' in sections.get('education', '').lower():
            strengths.append("Advanced educational qualifications")
        elif 'bachelor' in sections.get('education', '').lower():
            strengths.append("Solid educational foundation")

        if not strengths:
            strengths.append("Clear presentation of qualifications")
            strengths.append("Relevant background for the position")

        return "\n".join(f"• {s}" for s in strengths[:3])

    def _generate_weaknesses(
        self,
        sections: Dict[str, str],
        job_keywords: list,
        skills_matched: int,
        total_keywords: int
    ) -> str:
        """Generate weaknesses summary"""
        weaknesses = []

        match_ratio = skills_matched / total_keywords if total_keywords else 0

        if match_ratio < 0.5:
            weaknesses.append("Limited alignment with technical requirements")

        if len(sections.get('experience', '').split()) < 100:
            weaknesses.append("Could provide more detail on work experience")

        if not sections.get('education'):
            weaknesses.append("Educational background not clearly stated")

        missing_skills = set(job_keywords) - set(
            kw for kw in job_keywords if kw in sections.get('skills', '').lower()
        )
        if missing_skills and len(missing_skills) > 3:
            weaknesses.append(f"Missing some desired skills: {', '.join(list(missing_skills)[:3])}")

        if not weaknesses:
            weaknesses.append("Minor gaps in specific technical requirements")
            weaknesses.append("Could emphasize more recent experience")

        return "\n".join(f"• {w}" for w in weaknesses[:3])

    def _generate_reasoning(
        self,
        overall_score: float,
        technical_score: float,
        experience_score: float,
        education_score: float,
        skills_matched: int,
        total_keywords: int
    ) -> str:
        """Generate reasoning for the scores"""
        reasoning = f"""
The candidate received an overall score of {overall_score:.1f}/100 based on the following analysis:

Technical Skills ({technical_score:.1f}/100): The candidate demonstrates {skills_matched} out of {total_keywords} key technical requirements from the job description. {'Strong' if technical_score > 70 else 'Moderate' if technical_score > 50 else 'Limited'} alignment with the technical skill requirements.

Experience ({experience_score:.1f}/100): {'Extensive' if experience_score > 80 else 'Solid' if experience_score > 60 else 'Limited'} professional background demonstrated in the resume. The depth and relevance of experience {'strongly supports' if experience_score > 70 else 'moderately supports' if experience_score > 50 else 'partially supports'} the job requirements.

Education ({education_score:.1f}/100): {'Advanced' if education_score > 85 else 'Strong' if education_score > 75 else 'Adequate'} educational qualifications that {'exceed' if education_score > 85 else 'meet' if education_score > 70 else 'approach'} the position requirements.

Overall Assessment: {'Highly recommended' if overall_score > 80 else 'Recommended' if overall_score > 65 else 'Consider' if overall_score > 50 else 'May not be the best fit'} for the position based on the comprehensive analysis of technical skills, experience, and educational background.
"""
        return reasoning.strip()

    def _parse_llm_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parse LLM response into structured format"""
        # This would parse actual LLM output
        # Simplified stub for now
        return response


# Singleton instance
_llm_client = None


def get_llm_client() -> LLMClient:
    """Get or create LLM client instance"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
