"""
Client pour l'API Gemini de Google avec gestion intelligente des quotas
"""
import os
import logging
import asyncio
import google.genai as genai
from typing import Optional

logger = logging.getLogger(__name__)

class GeminiClient:
    """Client intelligent pour l'API Gemini avec fallback automatique"""
    
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        # Utilisez FLASH-LITE pour plus de requêtes gratuites (1500/jour vs 20 pour FLASH)
        self.model_name = 'gemini-2.5-flash-lite'
        
        if not self.api_key:
            logger.warning("⚠️ Aucune clé API Gemini trouvée. Mode simulation activé.")
        else:
            try:
                genai.configure(api_key=self.api_key)
                logger.info(f"✅ Client Gemini configuré avec le modèle: {self.model_name}")
            except Exception as e:
                logger.error(f"❌ Erreur de configuration Gemini: {e}")
                self.api_key = None
    
    async def ask_llm(self, prompt: str) -> str:
        """
        Envoie une question à Gemini avec gestion robuste des erreurs
        """
        # Mode simulation si pas de clé
        if not self.api_key:
            return await self._get_fallback_response(prompt)
        
        try:
            # Utilisation de asyncio pour éviter de bloquer
            response = await asyncio.to_thread(self._make_gemini_call, prompt)
            return response
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Détection spécifique des erreurs de quota
            if "quota" in error_msg or "rate limit" in error_msg or "429" in error_msg:
                logger.warning("Quota Gemini dépassé, basculement en mode simulation")
                return await self._get_fallback_response(prompt, quota_exceeded=True)
            elif "not found" in error_msg or "404" in error_msg:
                logger.error(f"Modèle {self.model_name} non trouvé. Essayez 'gemini-2.5-flash'")
                return "⚠️ **Erreur configuration** : Modèle Gemini non disponible. Vérifiez le nom du modèle."
            else:
                logger.error(f"Erreur API Gemini: {e}")
                return await self._get_fallback_response(prompt, error=True)
    
    def _make_gemini_call(self, prompt: str) -> str:
        """Appel synchrone à l'API Gemini"""
        try:
            model = genai.GenerativeModel(self.model_name)
            
            # Configuration pour des réponses concises et pertinentes
            generation_config = {
                "temperature": 0.7,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 800,
            }
            
            # Appel à l'API
            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            return response.text if response.text else "⚠️ L'API Gemini n'a pas retourné de réponse."
            
        except Exception as e:
            raise
    
    async def _get_fallback_response(self, prompt: str, 
                                     quota_exceeded: bool = False, 
                                     error: bool = False) -> str:
        """Réponses simulées intelligentes quand Gemini n'est pas disponible"""
        prompt_lower = prompt.lower()
        
        if quota_exceeded:
            return "🔄 **Quota dépassé** : J'ai utilisé toutes mes requêtes gratuites Gemini aujourd'hui (20/jour pour Flash, 1500/jour pour Flash-Lite). Réessayez demain ou passez au mode payant pour plus de requêtes."
        
        if error:
            return f"⚠️ **Erreur technique** : Impossible de contacter Gemini. Voici une réponse simulée sur : '{prompt[:50]}...'"
        
        # Réponses spécifiques au domaine de l'IA et de l'emploi
        if any(word in prompt_lower for word in ["bonjour", "salut", "hello", "coucou"]):
            return "👋 Bonjour ! Je suis NuroSync. Posez-moi une question sur l'IA et l'avenir du travail !"
        
        elif any(word in prompt_lower for word in ["ia", "intelligence artificielle", "ai"]):
            return self._get_ai_employment_response(prompt)
        
        elif any(word in prompt_lower for word in ["emploi", "travail", "métier", "carrière"]):
            return self._get_career_response(prompt)
        
        elif any(word in prompt_lower for word in ["ingénieur", "développeur", "technique", "programmation"]):
            return self._get_tech_response(prompt)
        
        else:
            return self._get_general_response(prompt)
    
    def _get_ai_employment_response(self, prompt: str) -> str:
        return f"""🤖 **Impact de l'IA sur l'emploi** :

Votre question : "{prompt}"

**Analyse (mode simulation) :**
• D'ici 2030, l'IA pourrait transformer 30% des heures travaillées (McKinsey)
• Métiers en croissance : Spécialiste IA, Éthicien tech, Formateur IA
• Compétences clés : Adaptation continue, Collaboration homme-machine

*Pour une analyse personnalisée par Gemini, configurez GEMINI_API_KEY*"""
    
    def _get_career_response(self, prompt: str) -> str:
        return f"""💼 **Avenir des carrières** :

"{prompt}"

**Perspectives :**
1. Les métiers évoluent vers plus de supervision des systèmes IA
2. Importance croissante des "soft skills" : créativité, empathie
3. L'apprentissage tout au long de la vie devient la norme

*Activez Gemini pour des conseils spécifiques à votre profil*"""
    
    def _get_tech_response(self, prompt: str) -> str:
        return f"""⚙️ **Futur des rôles techniques** :

"{prompt}"

**Évolution prévue :**
• Automatisation du code répétitif par l'IA
• Montée en compétence vers l'architecture système
• Nouveaux rôles : Prompt Engineer, AI Trainer

*Gemini peut générer des scénarios de carrière personnalisés*"""
    
    def _get_general_response(self, prompt: str) -> str:
        return f"""🧠 **NuroSync - Mode simulation** :

Question : "{prompt[:100]}..."

Je suis actuellement en mode simulation. Pour utiliser l'IA Gemini de Google :

1. Obtenez une clé GRATUITE sur : https://aistudio.google.com/
2. Ajoutez dans `.env` : `GEMINI_API_KEY=votre_clé`
3. Redémarrez le bot

Gemini Flash-Lite offre 1500 requêtes/jour gratuitement !"""
    
    def test_connection(self) -> str:
        """Teste la connexion à Gemini"""
        if not self.api_key:
            return "❌ Aucune clé API Gemini dans .env"
        
        try:
            # Test simple de la configuration
            import google.generativeai as genai_test
            genai_test.configure(api_key=self.api_key)
            
            # Liste les modèles disponibles
            models = genai_test.list_models()
            available = [model.name for model in models]
            
            if any(self.model_name in name for name in available):
                return f"✅ Gemini connecté (modèle: {self.model_name})"
            elif any('flash' in name.lower() for name in available):
                return "⚠️ Modèle Flash-Lite non trouvé, mais Flash disponible"
            else:
                return "❌ Aucun modèle Gemini disponible"
                
        except Exception as e:
            return f"❌ Échec connexion : {str(e)[:80]}"