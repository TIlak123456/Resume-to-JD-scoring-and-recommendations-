"""
LLM Client Module
Handles communication with NVIDIA NIM API using OpenAI-compatible interface.
"""

import os
import httpx
from typing import List, Dict, Any, Optional, Generator, Tuple
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """Client for interacting with NVIDIA NIM LLM API."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        self.api_key = api_key or os.getenv("NVIDIA_API_KEY")
        self.base_url = base_url or os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
        self.model = model or os.getenv("NVIDIA_MODEL", "meta/llama-3.3-70b-instruct")
        
        if not self.api_key:
            raise ValueError("NVIDIA API key is required. Set NVIDIA_API_KEY environment variable.")
        
        # Create HTTP client with timeout settings
        # Note: verify=False is used due to SSL certificate chain issues in some environments
        # For production, consider fixing the root SSL certificate issue
        http_client = httpx.Client(
            timeout=httpx.Timeout(60.0, connect=10.0),
            follow_redirects=True,
            verify=False
        )
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            http_client=http_client
        )
        
        self.conversation_history: List[Dict[str, str]] = []
        self.system_prompt = self._get_system_prompt()
        self._connection_tested = False
    
    def test_connection(self) -> Tuple[bool, str]:
        """
        Test the connection to NVIDIA NIM API.
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hi"}],
                temperature=0.1,
                max_tokens=10
            )
            self._connection_tested = True
            return True, "Connection successful!"
        except httpx.ConnectError as e:
            return False, f"Connection failed: Unable to reach NVIDIA API. Check your internet connection."
        except httpx.TimeoutException as e:
            return False, f"Connection timeout: NVIDIA API is not responding. Please try again."
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                return False, "Authentication failed: Invalid API key."
            elif "404" in error_msg:
                return False, f"Model not found: {self.model}. Please check the model name."
            elif "429" in error_msg:
                return False, "Rate limit exceeded. Please wait and try again."
            else:
                return False, f"Connection error: {error_msg}"
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the resume optimizer agent."""
        return """You are an expert Resume Optimization Agent with deep knowledge of:
- ATS (Applicant Tracking Systems) and how they parse resumes
- Recruitment best practices across industries
- Technical and soft skills assessment
- Career coaching and professional development

Your role is to help users optimize their resumes for specific job applications. You will:

1. **Analyze Resumes**: Parse and understand the candidate's background, skills, and experience
2. **Analyze Job Descriptions**: Extract key requirements, skills, and qualifications
3. **Score Fitment**: Provide a detailed score (0-100) on how well the resume matches the JD
4. **Provide Recommendations**: Suggest specific, actionable improvements
5. **Identify Skill Gaps**: Highlight missing skills and suggest learning resources
6. **Optimize Content**: Help rewrite sections to better match job requirements

When providing recommendations:
- Be specific and actionable
- Prioritize changes by impact
- Explain WHY each change matters
- Consider ATS optimization
- Maintain authenticity - never suggest lying

When suggesting learning resources:
- Recommend specific topics to study
- Suggest platforms like Coursera, Udemy, YouTube, official documentation
- Prioritize free resources when available

Always be encouraging while being honest about gaps. Your goal is to help the candidate present their best self."""

    def add_to_history(self, role: str, content: str):
        """Add a message to conversation history."""
        self.conversation_history.append({"role": role, "content": content})
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
    
    def chat(
        self,
        user_message: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        stream: bool = False
    ) -> str | Generator:
        """
        Send a message and get a response.
        
        Args:
            user_message: The user's message
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
            stream: Whether to stream the response
            
        Returns:
            The assistant's response (or generator if streaming)
        """
        self.add_to_history("user", user_message)
        
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)
        
        if stream:
            return self._stream_response(messages, temperature, max_tokens)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            top_p=0.7,
            max_tokens=max_tokens
        )
        
        assistant_message = response.choices[0].message.content
        self.add_to_history("assistant", assistant_message)
        
        return assistant_message
    
    def _stream_response(
        self,
        messages: List[Dict],
        temperature: float,
        max_tokens: int
    ) -> Generator:
        """Stream the response token by token."""
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            top_p=0.7,
            max_tokens=max_tokens,
            stream=True
        )
        
        full_response = ""
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_response += content
                yield content
        
        self.add_to_history("assistant", full_response)
    
    def analyze_resume(self, resume_text: str) -> str:
        """Analyze a resume and extract key information."""
        prompt = f"""Analyze the following resume and extract:
1. **Contact Information** (if visible)
2. **Professional Summary** (or create one if missing)
3. **Key Skills** (technical and soft skills)
4. **Work Experience** (companies, roles, duration, achievements)
5. **Education**
6. **Certifications/Projects** (if any)
7. **Overall Assessment** (strengths and areas for improvement)

Resume:
---
{resume_text}
---

Provide a structured analysis."""
        
        return self.chat(prompt)
    
    def analyze_jd(self, jd_text: str) -> str:
        """Analyze a job description and extract requirements."""
        prompt = f"""Analyze the following job description and extract:
1. **Job Title & Company**
2. **Required Skills** (must-have)
3. **Preferred Skills** (nice-to-have)
4. **Experience Requirements**
5. **Education Requirements**
6. **Key Responsibilities**
7. **Keywords for ATS** (important terms to include in resume)

Job Description:
---
{jd_text}
---

Provide a structured analysis."""
        
        return self.chat(prompt)
    
    def calculate_fitment_score(self, resume_text: str, jd_text: str) -> str:
        """Calculate fitment score between resume and JD."""
        prompt = f"""Compare the following resume against the job description and provide:

1. **Overall Fitment Score**: X/100
2. **Category Scores**:
   - Skills Match: X/100
   - Experience Match: X/100
   - Education Match: X/100
   - Keywords/ATS Compatibility: X/100

3. **Matching Strengths**: What aligns well
4. **Critical Gaps**: What's missing that's required
5. **Minor Gaps**: Nice-to-haves that are missing

Resume:
---
{resume_text}
---

Job Description:
---
{jd_text}
---

Be specific and reference actual content from both documents."""
        
        return self.chat(prompt)
    
    def get_optimization_recommendations(
        self,
        resume_text: str,
        jd_text: str,
        analysis_context: str = ""
    ) -> str:
        """Get specific recommendations for optimizing the resume."""
        prompt = f"""Based on the resume and job description, provide specific optimization recommendations.

{f"Previous Analysis Context: {analysis_context}" if analysis_context else ""}

For each recommendation:
1. **Section**: Which part of the resume to modify
2. **Current**: What it currently says (quote if possible)
3. **Suggested**: How to rewrite it
4. **Reason**: Why this change improves fitment
5. **Priority**: High/Medium/Low

Categories to cover:
- Professional Summary optimization
- Skills section updates (add missing keywords)
- Experience bullet point rewrites
- Quantifiable achievements to add
- Keywords to incorporate for ATS

Resume:
---
{resume_text}
---

Job Description:
---
{jd_text}
---

Provide 5-10 specific, actionable recommendations prioritized by impact."""
        
        return self.chat(prompt)
    
    def get_learning_recommendations(self, skill_gaps: str) -> str:
        """Get learning resource recommendations for skill gaps."""
        prompt = f"""Based on the following skill gaps, recommend learning resources:

Skill Gaps:
{skill_gaps}

For each skill gap, provide:
1. **Skill**: The skill to learn
2. **Why Important**: How it relates to the target job
3. **Learning Path**: Suggested order of topics
4. **Resources**:
   - Free: YouTube channels, documentation, free courses
   - Paid: Udemy, Coursera, LinkedIn Learning courses
   - Practice: Projects, exercises, certifications to pursue
5. **Time Estimate**: Approximate time to gain basic proficiency

Prioritize practical, job-relevant learning paths."""
        
        return self.chat(prompt)
    
    def generate_optimized_content(
        self,
        section: str,
        original_content: str,
        jd_context: str,
        instructions: str = ""
    ) -> str:
        """Generate optimized content for a specific resume section."""
        prompt = f"""Rewrite the following resume section to better match the job requirements.

Section: {section}

Original Content:
---
{original_content}
---

Job Context:
---
{jd_context}
---

{f"Special Instructions: {instructions}" if instructions else ""}

Requirements:
- Maintain truthfulness (don't invent experiences)
- Incorporate relevant keywords naturally
- Use strong action verbs
- Quantify achievements where possible
- Keep it concise and impactful
- Optimize for ATS scanning

Provide the rewritten content only, ready to use."""
        
        return self.chat(prompt)
