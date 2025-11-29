"""
Job Description Agent
Fetches and parses job descriptions from URLs or text using Gemini.
"""

import google.generativeai as genai
import json
import os
import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional


# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


async def fetch_job_from_url(url: str) -> str:
    """
    Fetch job description from URL and extract text.
    
    Args:
        url: Job posting URL (LinkedIn, Indeed, etc.)
        
    Returns:
        Extracted job description text
    """
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'lxml')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
        
    except Exception as e:
        print(f"❌ URL fetch error: {e}")
        return ""


async def analyze_job_description(job_text: str, job_url: Optional[str] = None) -> Dict[str, Any]:
    """
    Parse job description and extract structured requirements using Gemini.
    
    Args:
        job_text: Job description text
        job_url: Optional URL of the job posting
        
    Returns:
        Structured job summary with requirements
    """
    
    prompt = f"""
You are a job description analysis expert. Extract structured information from the following job posting.

Job Description:
{job_text}

Return ONLY valid JSON in this exact format:
{{
    "job_title": "Job title",
    "company": "Company name",
    "location": "Location or Remote",
    "job_requirements": {{
        "hard_skills": ["Python", "React", "SQL"],
        "soft_skills": ["Communication", "Teamwork"],
        "responsibilities": ["Design systems", "Lead team"],
        "must_have": ["5+ years experience", "Bachelor's degree"],
        "nice_to_have": ["Master's degree", "Startup experience"]
    }}
}}

Be specific and extract as many details as possible. Focus on:
- Technical skills (programming languages, frameworks, tools)
- Soft skills (communication, leadership, problem-solving)
- Key responsibilities
- Required qualifications vs preferred qualifications
"""
    
    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        
        # Clean response text
        text = response.text.strip()
        
        # Remove markdown code blocks if present
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        # Parse JSON
        parsed_data = json.loads(text)
        
        # Add URL if provided
        if job_url:
            parsed_data["job_url"] = job_url
        
        # Add full description
        parsed_data["job_description"] = job_text
        
        return parsed_data
        
    except Exception as e:
        print(f"❌ Job analysis error: {e}")
        # Return minimal structure on error
        return {
            "job_title": "Unknown",
            "company": "Unknown",
            "location": "Unknown",
            "job_url": job_url,
            "job_description": job_text,
            "job_requirements": {
                "hard_skills": [],
                "soft_skills": [],
                "responsibilities": [],
                "must_have": [],
                "nice_to_have": []
            }
        }
