"""
Resume Parser Module
Handles parsing of PDF, DOCX, and DOC files to extract text content.
"""

import io
from pathlib import Path
from typing import Optional, Dict, Any
import pdfplumber
from docx import Document


def parse_pdf(file_content: bytes) -> str:
    """Extract text from PDF file."""
    text_content = []
    with pdfplumber.open(io.BytesIO(file_content)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_content.append(page_text)
    return "\n\n".join(text_content)


def parse_docx(file_content: bytes) -> str:
    """Extract text from DOCX file."""
    doc = Document(io.BytesIO(file_content))
    text_content = []
    
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            text_content.append(paragraph.text)
    
    # Also extract text from tables
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_text:
                text_content.append(" | ".join(row_text))
    
    return "\n".join(text_content)


def parse_doc(file_content: bytes) -> str:
    """
    Extract text from DOC file.
    Note: For .doc files, we attempt basic extraction.
    For full support, consider using antiword or LibreOffice conversion.
    """
    # Try to extract text using basic binary parsing
    # This is a simplified approach - .doc files are complex
    try:
        text = file_content.decode('utf-8', errors='ignore')
        # Filter out non-printable characters
        cleaned = ''.join(char for char in text if char.isprintable() or char in '\n\t ')
        return cleaned
    except Exception:
        return "Error: Unable to parse .doc file. Please convert to .docx or .pdf format."


def parse_resume(file_content: bytes, filename: str) -> Dict[str, Any]:
    """
    Parse resume file and extract text content.
    
    Args:
        file_content: Raw bytes of the uploaded file
        filename: Name of the file to determine format
        
    Returns:
        Dictionary with parsed content and metadata
    """
    extension = Path(filename).suffix.lower()
    
    result = {
        "filename": filename,
        "format": extension,
        "text": "",
        "success": False,
        "error": None
    }
    
    try:
        if extension == ".pdf":
            result["text"] = parse_pdf(file_content)
            result["success"] = True
        elif extension == ".docx":
            result["text"] = parse_docx(file_content)
            result["success"] = True
        elif extension == ".doc":
            result["text"] = parse_doc(file_content)
            result["success"] = True
            if "Error:" in result["text"]:
                result["success"] = False
                result["error"] = result["text"]
        else:
            result["error"] = f"Unsupported file format: {extension}"
            
    except Exception as e:
        result["error"] = f"Error parsing file: {str(e)}"
        
    return result


def extract_sections(resume_text: str) -> Dict[str, str]:
    """
    Attempt to identify common resume sections.
    This is a heuristic-based approach.
    """
    sections = {
        "contact": "",
        "summary": "",
        "experience": "",
        "education": "",
        "skills": "",
        "projects": "",
        "certifications": "",
        "other": ""
    }
    
    # Common section headers
    section_keywords = {
        "contact": ["contact", "email", "phone", "address"],
        "summary": ["summary", "objective", "profile", "about"],
        "experience": ["experience", "work history", "employment", "professional experience"],
        "education": ["education", "academic", "qualification", "degree"],
        "skills": ["skills", "technical skills", "competencies", "technologies"],
        "projects": ["projects", "portfolio", "work samples"],
        "certifications": ["certifications", "certificates", "licenses", "credentials"]
    }
    
    lines = resume_text.split('\n')
    current_section = "other"
    
    for line in lines:
        line_lower = line.lower().strip()
        
        # Check if this line is a section header
        for section, keywords in section_keywords.items():
            if any(keyword in line_lower for keyword in keywords):
                if len(line_lower) < 50:  # Likely a header, not content
                    current_section = section
                    break
        
        sections[current_section] += line + "\n"
    
    return sections
