import PyPDF2
import re
from typing import Dict, List, Optional
import json


class ResumeParser:
    """Parse resume PDF and extract relevant information."""

    # Common skill keywords (can be extended)
    SKILL_KEYWORDS = [
        "python", "java", "javascript", "typescript", "react", "angular", "vue",
        "node.js", "express", "fastapi", "django", "flask", "spring", "golang",
        "c++", "c#", ".net", "ruby", "php", "swift", "kotlin", "rust",
        "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
        "docker", "kubernetes", "aws", "azure", "gcp", "terraform",
        "git", "jenkins", "gitlab", "github", "ci/cd",
        "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn",
        "data analysis", "pandas", "numpy", "matplotlib",
        "html", "css", "sass", "tailwind", "bootstrap",
        "rest api", "graphql", "microservices", "agile", "scrum",
        "leadership", "management", "communication", "problem-solving"
    ]

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.text = ""

    def extract_text(self) -> str:
        """Extract text from PDF."""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                self.text = text
                return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""

    def extract_email(self) -> Optional[str]:
        """Extract email from resume text."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, self.text)
        return matches[0] if matches else None

    def extract_phone(self) -> Optional[str]:
        """Extract phone number from resume text."""
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'
        matches = re.findall(phone_pattern, self.text)
        return matches[0] if matches else None

    def extract_skills(self) -> List[str]:
        """Extract skills from resume text."""
        text_lower = self.text.lower()
        found_skills = []

        for skill in self.SKILL_KEYWORDS:
            if skill.lower() in text_lower:
                found_skills.append(skill.title())

        return list(set(found_skills))  # Remove duplicates

    def extract_education(self) -> Dict:
        """Extract education information from resume text."""
        education = {
            "degrees": [],
            "institutions": []
        }

        # Common degree patterns
        degree_patterns = [
            r"Bachelor(?:'s)?(?:\s+of\s+\w+)?",
            r"Master(?:'s)?(?:\s+of\s+\w+)?",
            r"PhD|Ph\.D\.",
            r"B\.S\.|B\.A\.|M\.S\.|M\.A\.|MBA",
            r"Associate(?:'s)?\s+Degree"
        ]

        for pattern in degree_patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            education["degrees"].extend(matches)

        # Extract university/college names (simplified)
        university_pattern = r"(?:University|College|Institute)\s+of\s+\w+"
        universities = re.findall(university_pattern, self.text, re.IGNORECASE)
        education["institutions"].extend(universities)

        return education

    def extract_experience(self) -> List[Dict]:
        """Extract work experience (basic extraction)."""
        experience = []

        # Look for year ranges that might indicate work periods
        year_pattern = r'(20\d{2})\s*[-–—]\s*(20\d{2}|Present|Current)'
        matches = re.findall(year_pattern, self.text, re.IGNORECASE)

        for match in matches:
            experience.append({
                "start_year": match[0],
                "end_year": match[1]
            })

        return experience

    def parse(self) -> Dict:
        """Parse resume and return structured data."""
        self.extract_text()

        return {
            "email": self.extract_email(),
            "phone": self.extract_phone(),
            "skills": self.extract_skills(),
            "education": self.extract_education(),
            "experience": self.extract_experience(),
            "raw_text": self.text[:500]  # First 500 chars for reference
        }


def parse_resume(pdf_path: str) -> Dict:
    """Convenience function to parse resume."""
    parser = ResumeParser(pdf_path)
    return parser.parse()
