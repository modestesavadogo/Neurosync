"""
Profile analysis service using Gemini
"""
import os
import json
import logging
from typing import Dict, Any, List
import google.generativeai as genai
from models.profile import Profile
from config import CAREER_DOMAINS

logger = logging.getLogger(__name__)

class ProfileAnalyzer:
    """Analyzes user profiles to extract career information"""
    
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        else:
            self.model = None
            logger.warning("No Gemini API key found. Using fallback analysis.")
    
    async def analyze_text(self, text: str) -> Dict[str, Any]:
        """Analyze profile text using Gemini or fallback"""
        
        if self.model:
            return await self._analyze_with_gemini(text)
        else:
            return self._analyze_with_fallback(text)
    
    async def _analyze_with_gemini(self, text: str) -> Dict[str, Any]:
        """Use Gemini for detailed analysis"""
        try:
            prompt = f"""Analyze this professional profile and extract structured information:
            
            {text[:3000]}
            
            Extract and return ONLY a valid JSON object with these exact keys:
            - "primary_domain" (one of: engineering, data_science, design, business, research, other)
            - "skills" (list of specific skills mentioned)
            - "experience_level" (entry, mid, senior, executive, student)
            - "job_titles" (list of job titles mentioned)
            - "industry" (main industry/field)
            - "strengths" (list of key strengths)
            - "improvement_areas" (list of potential areas to improve)
            
            Return ONLY the JSON object, nothing else."""
            
            response = await self.model.generate_content_async(prompt)
            result_text = response.text.strip()
            
            # Clean response (remove markdown code blocks)
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            
            return json.loads(result_text)
            
        except Exception as e:
            logger.error(f"Gemini analysis failed: {e}")
            return self._analyze_with_fallback(text)
    
    def _analyze_with_fallback(self, text: str) -> Dict[str, Any]:
        """Fallback analysis when Gemini is not available"""
        text_lower = text.lower()
        
        # Determine domain
        primary_domain = "other"
        for domain, keywords in CAREER_DOMAINS.items():
            if any(keyword in text_lower for keyword in keywords):
                primary_domain = domain
                break
        
        # Extract common skills
        common_skills = ["python", "java", "javascript", "sql", "communication", 
                        "teamwork", "leadership", "problem solving", "project management"]
        
        skills_found = [skill for skill in common_skills if skill in text_lower]
        
        return {
            "primary_domain": primary_domain,
            "skills": skills_found[:10] if skills_found else ["General skills"],
            "experience_level": self._guess_experience_level(text),
            "job_titles": self._extract_job_titles(text),
            "industry": "Technology",
            "strengths": ["Adaptable", "Quick learner"],
            "improvement_areas": ["AI literacy", "Technical depth"]
        }
    
    def _guess_experience_level(self, text: str) -> str:
        """Guess experience level based on keywords"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["executive", "director", "vp", "head of"]):
            return "executive"
        elif any(word in text_lower for word in ["senior", "lead", "principal", "manager"]):
            return "senior"
        elif any(word in text_lower for word in ["junior", "entry", "graduate", "0-2", "1-3"]):
            return "entry"
        elif any(word in text_lower for word in ["student", "intern", "trainee"]):
            return "student"
        else:
            return "mid"
    
    def _extract_job_titles(self, text: str) -> List[str]:
        """Simple job title extraction"""
        titles = []
        common_titles = ["engineer", "developer", "analyst", "manager", "designer", 
                        "scientist", "consultant", "specialist", "architect"]
        
        words = text.lower().split()
        for i, word in enumerate(words):
            if word in common_titles and i > 0:
                potential_title = f"{words[i-1]} {word}"
                titles.append(potential_title.title())
        
        return titles[:5] if titles else ["Professional"]