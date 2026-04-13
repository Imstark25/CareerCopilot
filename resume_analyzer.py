import PyPDF2
from pathlib import Path
from typing import Optional
import re


class ResumeParser:
    """Handles resume parsing from various file formats."""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
        return text

    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            from docx import Document

            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {str(e)}")

    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return file.read()
        except Exception as e:
            raise ValueError(f"Error reading TXT: {str(e)}")

    @staticmethod
    def parse_resume(file_path: str) -> str:
        """Parse resume from any supported format."""
        file_ext = Path(file_path).suffix.lower()

        if file_ext == ".pdf":
            return ResumeParser.extract_text_from_pdf(file_path)
        elif file_ext == ".docx":
            return ResumeParser.extract_text_from_docx(file_path)
        elif file_ext == ".txt":
            return ResumeParser.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")

    @staticmethod
    def extract_email(text: str) -> Optional[str]:
        """Extract email from resume text."""
        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        match = re.search(email_pattern, text)
        return match.group(0) if match else None

    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        """Extract phone number from resume text."""
        phone_pattern = r"\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b"
        match = re.search(phone_pattern, text)
        return match.group(0) if match else None

    @staticmethod
    def extract_skills(text: str) -> list[str]:
        """Extract common skills from resume text."""
        common_skills = [
            "python",
            "javascript",
            "java",
            "sql",
            "aws",
            "gcp",
            "azure",
            "docker",
            "kubernetes",
            "react",
            "angular",
            "vue",
            "nodejs",
            "django",
            "flask",
            "machine learning",
            "data science",
            "ai",
            "llm",
            "git",
            "rest api",
            "graphql",
            "mongodb",
            "postgresql",
            "mysql",
            "redis",
            "elasticsearch",
            "agile",
            "scrum",
        ]

        text_lower = text.lower()
        found_skills = [skill for skill in common_skills if skill in text_lower]
        return list(set(found_skills))


class ResumeAnalyzer:
    """Analyzes resume content using various metrics."""

    @staticmethod
    def analyze_structure(text: str) -> dict:
        """Analyze the structure of the resume."""
        sections = [
            "education",
            "experience",
            "skills",
            "projects",
            "certifications",
            "languages",
            "awards",
        ]

        found_sections = []
        for section in sections:
            if section.lower() in text.lower():
                found_sections.append(section)

        return {
            "has_email": ResumeParser.extract_email(text) is not None,
            "has_phone": ResumeParser.extract_phone(text) is not None,
            "sections_found": found_sections,
            "total_length": len(text),
        }

    @staticmethod
    def get_resume_summary(text: str) -> dict:
        """Get a summary of the resume."""
        return {
            "email": ResumeParser.extract_email(text),
            "phone": ResumeParser.extract_phone(text),
            "skills": ResumeParser.extract_skills(text),
            "structure": ResumeAnalyzer.analyze_structure(text),
        }
