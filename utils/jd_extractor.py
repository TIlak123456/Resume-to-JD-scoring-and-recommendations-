"""
Job Description Extractor Module
Handles extraction of JD from URLs (LinkedIn, career sites) and manual input.
"""

import re
from typing import Dict, Any, Optional
import requests
from bs4 import BeautifulSoup


def extract_jd_from_url(url: str) -> Dict[str, Any]:
    """
    Attempt to extract job description from a URL.
    
    Args:
        url: URL to the job posting
        
    Returns:
        Dictionary with extracted content and metadata
    """
    result = {
        "url": url,
        "title": "",
        "company": "",
        "description": "",
        "success": False,
        "error": None,
        "requires_manual_input": False
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Try to extract job title
        title_selectors = [
            'h1.job-title', 'h1.posting-headline', '.job-title', 
            'h1[class*="title"]', 'h1[class*="job"]', 'h1'
        ]
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem and title_elem.text.strip():
                result["title"] = title_elem.text.strip()
                break
        
        # Try to extract company name
        company_selectors = [
            '.company-name', '.employer-name', '[class*="company"]',
            '[class*="employer"]', '.organization-name'
        ]
        for selector in company_selectors:
            company_elem = soup.select_one(selector)
            if company_elem and company_elem.text.strip():
                result["company"] = company_elem.text.strip()
                break
        
        # Try to extract job description
        jd_selectors = [
            '.job-description', '.description', '[class*="description"]',
            '.job-details', '.posting-content', 'article',
            '[class*="job-content"]', '[class*="details"]', 'main'
        ]
        
        for selector in jd_selectors:
            jd_elem = soup.select_one(selector)
            if jd_elem:
                text = jd_elem.get_text(separator='\n', strip=True)
                if len(text) > 200:  # Likely found the JD
                    result["description"] = clean_text(text)
                    result["success"] = True
                    break
        
        # Fallback: get all text from body
        if not result["success"]:
            body = soup.find('body')
            if body:
                text = body.get_text(separator='\n', strip=True)
                if len(text) > 200:
                    result["description"] = clean_text(text)
                    result["success"] = True
        
        # Check if it's a login-protected page
        if not result["success"] or len(result["description"]) < 100:
            login_indicators = ['sign in', 'log in', 'login', 'signin', 'authenticate']
            page_text = soup.get_text().lower()
            if any(indicator in page_text for indicator in login_indicators):
                result["requires_manual_input"] = True
                result["error"] = "This page appears to require login. Please copy and paste the job description manually."
                
    except requests.exceptions.Timeout:
        result["error"] = "Request timed out. Please try again or paste the JD manually."
        result["requires_manual_input"] = True
    except requests.exceptions.RequestException as e:
        result["error"] = f"Failed to fetch URL: {str(e)}"
        result["requires_manual_input"] = True
    except Exception as e:
        result["error"] = f"Error extracting JD: {str(e)}"
        result["requires_manual_input"] = True
        
    return result


def clean_text(text: str) -> str:
    """Clean and normalize extracted text."""
    # Remove excessive whitespace
    text = re.sub(r'\n\s*\n', '\n\n', text)
    text = re.sub(r' +', ' ', text)
    
    # Remove common noise
    noise_patterns = [
        r'Cookie.*?policy',
        r'Privacy.*?policy',
        r'Terms.*?conditions',
        r'©.*?\d{4}',
    ]
    for pattern in noise_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    return text.strip()


def detect_url_type(url: str) -> str:
    """Detect the type of job posting URL."""
    url_lower = url.lower()
    
    if 'linkedin.com' in url_lower:
        return 'linkedin'
    elif 'indeed.com' in url_lower:
        return 'indeed'
    elif 'glassdoor.com' in url_lower:
        return 'glassdoor'
    elif 'greenhouse.io' in url_lower or 'boards.greenhouse' in url_lower:
        return 'greenhouse'
    elif 'lever.co' in url_lower:
        return 'lever'
    elif 'workday' in url_lower:
        return 'workday'
    else:
        return 'generic'


def process_jd_input(input_text: str) -> Dict[str, Any]:
    """
    Process job description input - either URL or raw text.
    
    Args:
        input_text: Either a URL or raw JD text
        
    Returns:
        Dictionary with processed JD content
    """
    input_text = input_text.strip()
    
    # Check if input is a URL
    url_pattern = r'^https?://[^\s]+'
    if re.match(url_pattern, input_text):
        url_type = detect_url_type(input_text)
        result = extract_jd_from_url(input_text)
        result["source_type"] = "url"
        result["url_type"] = url_type
        return result
    
    # Input is raw text
    return {
        "description": input_text,
        "title": "",
        "company": "",
        "success": True,
        "source_type": "manual",
        "error": None,
        "requires_manual_input": False
    }


def extract_jd_requirements(jd_text: str) -> Dict[str, list]:
    """
    Extract structured requirements from JD text.
    This is a heuristic extraction - LLM will do deeper analysis.
    """
    requirements = {
        "required_skills": [],
        "preferred_skills": [],
        "experience_years": [],
        "education": [],
        "responsibilities": []
    }
    
    lines = jd_text.split('\n')
    current_section = None
    
    section_keywords = {
        "required_skills": ["required", "must have", "requirements", "qualifications"],
        "preferred_skills": ["preferred", "nice to have", "bonus", "plus"],
        "responsibilities": ["responsibilities", "duties", "what you'll do", "role"]
    }
    
    for line in lines:
        line_lower = line.lower().strip()
        
        # Detect section changes
        for section, keywords in section_keywords.items():
            if any(kw in line_lower for kw in keywords):
                current_section = section
                break
        
        # Extract bullet points
        if line.strip().startswith(('-', '•', '*', '–')) and current_section:
            item = line.strip().lstrip('-•*– ').strip()
            if item and len(item) > 10:
                requirements[current_section].append(item)
        
        # Extract years of experience
        exp_match = re.search(r'(\d+)\+?\s*(?:years?|yrs?)', line_lower)
        if exp_match:
            requirements["experience_years"].append(exp_match.group(0))
        
        # Extract education requirements
        edu_keywords = ["bachelor", "master", "phd", "degree", "bs", "ms", "mba"]
        if any(kw in line_lower for kw in edu_keywords):
            requirements["education"].append(line.strip())
    
    return requirements
