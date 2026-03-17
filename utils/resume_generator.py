"""
Resume Generator Module
Handles generation of optimized resumes in PDF and DOCX formats.
"""

import io
from typing import Dict, Any, Optional
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def generate_docx(content: Dict[str, Any], filename: str = "optimized_resume.docx") -> bytes:
    """
    Generate a DOCX resume from structured content.
    
    Args:
        content: Dictionary with resume sections
        filename: Output filename
        
    Returns:
        Bytes of the generated DOCX file
    """
    doc = Document()
    
    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # Add name/header
    if content.get("name"):
        header = doc.add_paragraph()
        header_run = header.add_run(content["name"])
        header_run.bold = True
        header_run.font.size = Pt(18)
        header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add contact info
    if content.get("contact"):
        contact = doc.add_paragraph()
        contact.add_run(content["contact"])
        contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()  # Spacer
    
    # Add sections
    section_order = ["summary", "experience", "skills", "education", "projects", "certifications"]
    section_titles = {
        "summary": "PROFESSIONAL SUMMARY",
        "experience": "PROFESSIONAL EXPERIENCE",
        "skills": "SKILLS",
        "education": "EDUCATION",
        "projects": "PROJECTS",
        "certifications": "CERTIFICATIONS"
    }
    
    for section_key in section_order:
        if content.get(section_key):
            # Section header
            section_header = doc.add_paragraph()
            header_run = section_header.add_run(section_titles.get(section_key, section_key.upper()))
            header_run.bold = True
            header_run.font.size = Pt(12)
            
            # Add horizontal line effect
            section_header.paragraph_format.space_after = Pt(6)
            
            # Section content
            section_content = content[section_key]
            if isinstance(section_content, list):
                for item in section_content:
                    if isinstance(item, dict):
                        # Experience/Education item
                        item_para = doc.add_paragraph()
                        if item.get("title"):
                            title_run = item_para.add_run(item["title"])
                            title_run.bold = True
                        if item.get("company"):
                            item_para.add_run(f" | {item['company']}")
                        if item.get("duration"):
                            item_para.add_run(f" | {item['duration']}")
                        
                        # Bullet points
                        if item.get("bullets"):
                            for bullet in item["bullets"]:
                                bullet_para = doc.add_paragraph(bullet, style='List Bullet')
                    else:
                        # Simple list item
                        doc.add_paragraph(str(item), style='List Bullet')
            else:
                # Plain text content
                doc.add_paragraph(str(section_content))
            
            doc.add_paragraph()  # Spacer between sections
    
    # Save to bytes
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def generate_pdf(content: Dict[str, Any], filename: str = "optimized_resume.pdf") -> bytes:
    """
    Generate a PDF resume from structured content.
    
    Args:
        content: Dictionary with resume sections
        filename: Output filename
        
    Returns:
        Bytes of the generated PDF file
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    styles.add(ParagraphStyle(
        name='Name',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=1,  # Center
        spaceAfter=6
    ))
    
    styles.add(ParagraphStyle(
        name='Contact',
        parent=styles['Normal'],
        fontSize=10,
        alignment=1,  # Center
        spaceAfter=12
    ))
    
    styles.add(ParagraphStyle(
        name='SectionHeader',
        parent=styles['Heading2'],
        fontSize=12,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.HexColor('#2c3e50')
    ))
    
    styles.add(ParagraphStyle(
        name='Content',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6
    ))
    
    styles.add(ParagraphStyle(
        name='Bullet',
        parent=styles['Normal'],
        fontSize=10,
        leftIndent=20,
        spaceAfter=3
    ))
    
    story = []
    
    # Add name
    if content.get("name"):
        story.append(Paragraph(content["name"], styles['Name']))
    
    # Add contact
    if content.get("contact"):
        story.append(Paragraph(content["contact"], styles['Contact']))
    
    # Add sections
    section_order = ["summary", "experience", "skills", "education", "projects", "certifications"]
    section_titles = {
        "summary": "PROFESSIONAL SUMMARY",
        "experience": "PROFESSIONAL EXPERIENCE",
        "skills": "SKILLS",
        "education": "EDUCATION",
        "projects": "PROJECTS",
        "certifications": "CERTIFICATIONS"
    }
    
    for section_key in section_order:
        if content.get(section_key):
            # Section header
            story.append(Paragraph(
                section_titles.get(section_key, section_key.upper()),
                styles['SectionHeader']
            ))
            
            # Section content
            section_content = content[section_key]
            if isinstance(section_content, list):
                for item in section_content:
                    if isinstance(item, dict):
                        # Experience/Education item
                        header_text = ""
                        if item.get("title"):
                            header_text += f"<b>{item['title']}</b>"
                        if item.get("company"):
                            header_text += f" | {item['company']}"
                        if item.get("duration"):
                            header_text += f" | {item['duration']}"
                        
                        if header_text:
                            story.append(Paragraph(header_text, styles['Content']))
                        
                        # Bullet points
                        if item.get("bullets"):
                            for bullet in item["bullets"]:
                                story.append(Paragraph(f"• {bullet}", styles['Bullet']))
                    else:
                        story.append(Paragraph(f"• {item}", styles['Bullet']))
            else:
                story.append(Paragraph(str(section_content), styles['Content']))
            
            story.append(Spacer(1, 6))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_from_text(
    optimized_text: str,
    original_format: str = "docx"
) -> bytes:
    """
    Generate a resume file from optimized text content.
    This is a simpler approach when we have plain text output from LLM.
    
    Args:
        optimized_text: The optimized resume text
        original_format: Desired output format ('pdf' or 'docx')
        
    Returns:
        Bytes of the generated file
    """
    if original_format.lower() == "pdf":
        return _text_to_pdf(optimized_text)
    else:
        return _text_to_docx(optimized_text)


def _text_to_docx(text: str) -> bytes:
    """Convert plain text to DOCX."""
    doc = Document()
    
    # Set margins
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # Split text into paragraphs and add to document
    paragraphs = text.split('\n')
    
    for para_text in paragraphs:
        para_text = para_text.strip()
        if not para_text:
            doc.add_paragraph()
            continue
        
        # Detect headers (all caps or short lines)
        if para_text.isupper() and len(para_text) < 50:
            p = doc.add_paragraph()
            run = p.add_run(para_text)
            run.bold = True
            run.font.size = Pt(12)
        elif para_text.startswith(('•', '-', '*')):
            # Bullet point
            doc.add_paragraph(para_text.lstrip('•-* '), style='List Bullet')
        else:
            doc.add_paragraph(para_text)
    
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def _text_to_pdf(text: str) -> bytes:
    """Convert plain text to PDF."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    styles = getSampleStyleSheet()
    
    styles.add(ParagraphStyle(
        name='Header',
        parent=styles['Heading2'],
        fontSize=12,
        spaceBefore=12,
        spaceAfter=6
    ))
    
    styles.add(ParagraphStyle(
        name='Content',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=4
    ))
    
    story = []
    paragraphs = text.split('\n')
    
    for para_text in paragraphs:
        para_text = para_text.strip()
        if not para_text:
            story.append(Spacer(1, 6))
            continue
        
        # Detect headers
        if para_text.isupper() and len(para_text) < 50:
            story.append(Paragraph(f"<b>{para_text}</b>", styles['Header']))
        elif para_text.startswith(('•', '-', '*')):
            clean_text = para_text.lstrip('•-* ')
            story.append(Paragraph(f"• {clean_text}", styles['Content']))
        else:
            story.append(Paragraph(para_text, styles['Content']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
