"""
Personalized development plan generator
"""
import os
import json
import logging
from typing import Dict, Any, List
import google.generativeai as genai

logger = logging.getLogger(__name__)

class PlanGenerator:
    """Generates personalized development plans"""
    
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        else:
            self.model = None
    
    async def generate_plan(self, user_profile: Dict[str, Any], 
                           evaluations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate personalized development plan"""
        
        if self.model and evaluations:
            return await self._generate_with_gemini(user_profile, evaluations)
        else:
            return self._generate_basic_plan(user_profile)
    
    async def _generate_with_gemini(self, user_profile: Dict[str, Any], 
                                   evaluations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate plan using Gemini"""
        try:
            # Analyze evaluation history
            avg_score = sum(e.get("overall_score", 5) for e in evaluations) / len(evaluations)
            common_weaknesses = []
            
            for eval in evaluations:
                weaknesses = eval.get("areas_for_improvement", [])
                common_weaknesses.extend(weaknesses[:2])
            
            prompt = f"""Create a personalized 3-month professional development plan.
            
            PROFESSIONAL PROFILE:
            - Domain: {user_profile.get('primary_domain')}
            - Level: {user_profile.get('experience_level')}
            - Skills: {', '.join(user_profile.get('skills', [])[:10])}
            
            PERFORMANCE ANALYSIS:
            - Average score: {avg_score:.1f}/10
            - Common areas for improvement: {', '.join(set(common_weaknesses[:5]))}
            
            Create a comprehensive development plan focused on preparing for AI integration in their field.
            
            Return ONLY a JSON object with these keys:
            - "plan_title": Name of the plan
            - "overview": Brief description
            - "timeline": "3 months"
            - "goals": List of 3-5 SMART goals
            - "monthly_breakdown": Object with "month1", "month2", "month3" each containing:
              * "focus_areas": List of areas to focus on
              * "learning_resources": Specific resources (courses, books, projects)
              * "actions": Concrete actions to take
            - "success_metrics": How to measure progress
            - "ai_preparation": Specific steps to prepare for AI impact
            - "estimated_time": Weekly time commitment
            
            Make it actionable, realistic, and tailored to their specific profile."""
            
            response = await self.model.generate_content_async(prompt)
            result_text = response.text.strip()
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            
            plan = json.loads(result_text)
            plan["generated_for"] = user_profile.get("primary_domain", "general")
            
            return plan
            
        except Exception as e:
            logger.error(f"Gemini plan generation failed: {e}")
            return self._generate_basic_plan(user_profile)
    
    def _generate_basic_plan(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a basic development plan"""
        
        domain = user_profile.get("primary_domain", "general")
        
        plan_templates = {
            "engineering": {
                "goals": ["Master one AI tool relevant to your stack", "Complete a project using AI APIs", "Improve system design skills"],
                "resources": ["Fast.ai course", "Designing Data-Intensive Applications book", "AI conference talks"]
            },
            "data_science": {
                "goals": ["Learn ML deployment", "Improve data storytelling", "Understand AI ethics"],
                "resources": ["MLOps Zoomcamp", "Storytelling with Data book", "AI ethics podcasts"]
            }
        }
        
        template = plan_templates.get(domain, plan_templates["engineering"])
        
        return {
            "plan_title": f"AI Readiness Plan for {domain.title()}",
            "overview": f"3-month plan to enhance your {domain} skills and prepare for AI integration",
            "timeline": "3 months",
            "goals": template["goals"],
            "monthly_breakdown": {
                "month1": {
                    "focus_areas": ["Foundation", "Skill assessment"],
                    "learning_resources": ["Online course on AI basics", "Technical book"],
                    "actions": ["Complete one course", "Identify 3 skills to improve"]
                },
                "month2": {
                    "focus_areas": ["Application", "Project work"],
                    "learning_resources": template["resources"],
                    "actions": ["Start a small project", "Join relevant community"]
                },
                "month3": {
                    "focus_areas": ["Integration", "Future-proofing"],
                    "learning_resources": ["Advanced tutorials", "Industry reports"],
                    "actions": ["Complete project", "Create learning roadmap"]
                }
            },
            "success_metrics": ["Completed projects", "New skills demonstrated", "Confidence in AI tools"],
            "ai_preparation": ["Learn prompt engineering", "Understand AI limitations", "Explore automation opportunities"],
            "estimated_time": "5-7 hours per week",
            "generated_for": domain
        }