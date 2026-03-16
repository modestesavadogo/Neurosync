"""
Scenario generation engine
"""
import os
import json
import random
import logging
from typing import Dict, Any, List
import google.generativeai as genai
from config import SCENARIO_TEMPLATES

logger = logging.getLogger(__name__)

class ScenarioEngine:
    """Generates career development scenarios"""
    
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        else:
            self.model = None
    
    async def generate_scenario(self, user_profile: Dict[str, Any], 
                               scenario_type: str = "problem_solving") -> Dict[str, Any]:
        """Generate a personalized scenario"""
        
        domain = user_profile.get("primary_domain", "engineering")
        skills = user_profile.get("skills", [])
        level = user_profile.get("experience_level", "mid")
        
        if self.model:
            return await self._generate_with_gemini(domain, skills, level, scenario_type)
        else:
            return self._generate_with_template(domain, skills, level)
    
    async def _generate_with_gemini(self, domain: str, skills: List[str], 
                                   level: str, scenario_type: str) -> Dict[str, Any]:
        """Generate scenario using Gemini"""
        try:
            prompt = f"""Generate a realistic career development scenario for a {level}-level {domain} professional.
            
            Skills to consider: {', '.join(skills[:5]) if skills else 'General technical skills'}
            
            Scenario type: {scenario_type}
            
            The scenario should:
            1. Be a practical, real-world challenge they might face in the next 3-5 years
            2. Involve AI/technology integration in their domain
            3. Test problem-solving, decision-making, and adaptability
            4. Have clear success criteria
            
            Return a JSON object with these keys:
            - "title": A descriptive title
            - "description": Detailed scenario description (2-3 paragraphs)
            - "challenge": The specific problem to solve
            - "questions": List of 3-5 questions to guide their thinking
            - "evaluation_criteria": What will be evaluated in their response
            - "expected_skills": Skills this scenario tests"""
            
            response = await self.model.generate_content_async(prompt)
            result_text = response.text.strip()
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            
            scenario = json.loads(result_text)
            scenario["domain"] = domain
            scenario["difficulty"] = self._determine_difficulty(level)
            
            return scenario
            
        except Exception as e:
            logger.error(f"Gemini scenario generation failed: {e}")
            return self._generate_with_template(domain, skills, level)
    
    def _generate_with_template(self, domain: str, skills: List[str], 
                               level: str) -> Dict[str, Any]:
        """Generate scenario from templates"""
        
        templates = SCENARIO_TEMPLATES.get(domain, SCENARIO_TEMPLATES["engineering"])
        template = random.choice(templates)
        
        # Fill template with domain-specific details
        if domain == "engineering":
            process = random.choice(["code review", "deployment", "testing", "maintenance"])
            problem = random.choice(["system scaling", "legacy migration", "security vulnerability"])
            description = template.format(process=process, problem=problem)
        elif domain == "data_science":
            outcome = random.choice(["customer churn", "sales forecast", "anomaly detection"])
            use_case = random.choice(["healthcare diagnostics", "financial fraud", "supply chain"])
            description = template.format(outcome=outcome, use_case=use_case)
        else:
            description = template.format(process="workflow", problem="challenge")
        
        return {
            "title": f"{domain.title()} AI Challenge",
            "description": description,
            "challenge": "Develop a comprehensive solution addressing both technical and ethical aspects.",
            "questions": [
                "What would be your first step?",
                "How would you integrate AI tools?",
                "What potential issues do you foresee?",
                "How would you measure success?"
            ],
            "evaluation_criteria": ["Technical accuracy", "Creativity", "Practicality", "Ethical consideration"],
            "expected_skills": skills[:5] if skills else ["Problem solving", "Critical thinking"],
            "domain": domain,
            "difficulty": self._determine_difficulty(level)
        }
    
    def _determine_difficulty(self, level: str) -> str:
        """Determine scenario difficulty based on experience level"""
        difficulty_map = {
            "student": "easy",
            "entry": "easy",
            "mid": "medium",
            "senior": "hard",
            "executive": "hard"
        }
        return difficulty_map.get(level, "medium")