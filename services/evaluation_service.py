"""
Evaluation service for scenario responses
"""
import os
import json
import logging
from typing import Dict, Any
import google.generativeai as genai

logger = logging.getLogger(__name__)

class EvaluationService:
    """Evaluates user responses to scenarios"""
    
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        else:
            self.model = None
    
    async def evaluate_response(self, scenario: Dict[str, Any], 
                               user_answer: str, 
                               user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate user's response to a scenario"""
        
        if self.model:
            return await self._evaluate_with_gemini(scenario, user_answer, user_profile)
        else:
            return self._evaluate_with_fallback(scenario, user_answer)
    
    async def _evaluate_with_gemini(self, scenario: Dict[str, Any], 
                                   user_answer: str, 
                                   user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Use Gemini for detailed evaluation"""
        try:
            prompt = f"""Evaluate this professional's response to a career scenario.
            
            SCENARIO: {scenario.get('title')}
            {scenario.get('description')}
            
            USER'S BACKGROUND: {user_profile.get('primary_domain')} professional at {user_profile.get('experience_level')} level.
            
            USER'S RESPONSE: {user_answer}
            
            Evaluation Criteria from Scenario: {scenario.get('evaluation_criteria', [])}
            
            Provide a comprehensive evaluation. Return ONLY a JSON object with these keys:
            - "overall_score" (1-10)
            - "strengths": List what they did well
            - "areas_for_improvement": Specific areas to work on
            - "skill_scores": Object with scores for each criteria (1-5 scale)
            - "feedback": Detailed constructive feedback (2-3 paragraphs)
            - "ai_readiness_score": How prepared they are for AI integration (1-10)
            - "recommended_next_steps": List 3 actionable steps
            
            Be specific, constructive, and focus on growth."""
            
            response = await self.model.generate_content_async(prompt)
            result_text = response.text.strip()
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            
            evaluation = json.loads(result_text)
            
            # Add metadata
            evaluation["scenario_id"] = scenario.get("id")
            evaluation["domain"] = scenario.get("domain")
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Gemini evaluation failed: {e}")
            return self._evaluate_with_fallback(scenario, user_answer)
    
    def _evaluate_with_fallback(self, scenario: Dict[str, Any], 
                               user_answer: str) -> Dict[str, Any]:
        """Fallback evaluation"""
        
        answer_length = len(user_answer.split())
        
        # Simple scoring based on answer characteristics
        if answer_length > 100:
            overall_score = 7
            ai_readiness = 6
        elif answer_length > 50:
            overall_score = 5
            ai_readiness = 4
        else:
            overall_score = 3
            ai_readiness = 2
        
        return {
            "overall_score": overall_score,
            "strengths": ["Provided a response", "Engaged with the scenario"],
            "areas_for_improvement": ["Add more detail", "Consider AI integration", "Think long-term"],
            "skill_scores": {
                "technical": min(overall_score, 5),
                "creativity": min(overall_score - 1, 5),
                "communication": min(overall_score, 5),
                "strategic": min(overall_score - 2, 5)
            },
            "feedback": "Thanks for your response. To improve, focus on providing more detailed solutions and specifically address how AI tools could enhance your approach.",
            "ai_readiness_score": ai_readiness,
            "recommended_next_steps": [
                "Research AI applications in your field",
                "Practice explaining technical concepts clearly",
                "Try breaking down complex problems into steps"
            ],
            "scenario_id": scenario.get("id"),
            "domain": scenario.get("domain", "general")
        }