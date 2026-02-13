import PyPDF2
import docx
import re
from typing import Dict, Any, List
from pathlib import Path


class ResumeParser:
    """Extract text and basic information from resumes"""

    def __init__(self):
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_pattern = re.compile(r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]')
        self.url_pattern = re.compile(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
        return text

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {str(e)}")

    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read()

    def extract_text(self, file_path: str) -> str:
        """Extract text from resume based on file extension"""
        path = Path(file_path)
        extension = path.suffix.lower()

        if extension == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif extension in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        elif extension == '.txt':
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")

    def extract_contact_info(self, text: str) -> Dict[str, Any]:
        """Extract contact information from resume text"""
        emails = self.email_pattern.findall(text)
        phones = self.phone_pattern.findall(text)

        # Extract name (assume first line or first few words are name)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        name = lines[0] if lines else ""

        return {
            "name": name[:255],  # Limit to DB field size
            "email": emails[0] if emails else None,
            "phone": phones[0] if phones else None
        }

    def extract_sections(self, text: str) -> Dict[str, str]:
        """Extract common resume sections"""
        sections = {
            "education": "",
            "experience": "",
            "skills": "",
            "summary": ""
        }

        # Common section headers
        education_keywords = ['education', 'academic', 'qualification']
        experience_keywords = ['experience', 'employment', 'work history', 'professional']
        skills_keywords = ['skills', 'technical skills', 'competencies', 'expertise']
        summary_keywords = ['summary', 'objective', 'profile', 'about']

        text_lower = text.lower()
        lines = text.split('\n')

        current_section = None
        section_content = []

        for line in lines:
            line_lower = line.lower().strip()

            # Check for section headers
            if any(keyword in line_lower for keyword in education_keywords):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'education'
                section_content = []
            elif any(keyword in line_lower for keyword in experience_keywords):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'experience'
                section_content = []
            elif any(keyword in line_lower for keyword in skills_keywords):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'skills'
                section_content = []
            elif any(keyword in line_lower for keyword in summary_keywords):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'summary'
                section_content = []
            elif current_section:
                section_content.append(line)

        # Add last section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)

        return sections

    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        """Parse resume and extract all information"""
        text = self.extract_text(file_path)
        contact_info = self.extract_contact_info(text)
        sections = self.extract_sections(text)

        return {
            "raw_text": text,
            "contact_info": contact_info,
            "sections": sections,
            "word_count": len(text.split()),
            "char_count": len(text)
        }
