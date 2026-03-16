"""
Scenario management cog
"""
import discord
from discord import app_commands
from discord.ext import commands
import logging
from datetime import datetime

from database.database import get_db
from models.user import User
from models.profile import Profile
from models.scenario import ScenarioResult
from services.scenario_engine import ScenarioEngine
from services.evaluation_service import EvaluationService

logger = logging.getLogger(__name__)

class ScenarioCog(commands.Cog):
    """Scenario and evaluation commands"""
    
    def __init__(self, bot):
        self.bot = bot
        self.scenario_engine = ScenarioEngine()
        self.evaluator = EvaluationService()
        self.active_scenarios = {}  # user_id -> scenario_data
    
    @app_commands.command(name="start_scenario", description="Start a new career development scenario")
    async def start_scenario_command(self, interaction: discord.Interaction):
        """Start a new scenario"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            db = next(get_db())
            
            # Get user profile
            user = db.query(User).filter(
                User.discord_id == str(interaction.user.id)
            ).first()
            
            if not user:
                await interaction.followup.send(
                    "Please upload your profile first with `/upload`.",
                    ephemeral=True
                )
                return
            
            profile = db.query(Profile).filter(
                Profile.user_id == user.id
            ).order_by(Profile.created_at.desc()).first()
            
            if not profile:
                await interaction.followup.send(
                    "Please upload your profile first with `/upload`.",
                    ephemeral=True
                )
                return
            
            # Generate scenario
            profile_data = {
                "primary_domain": profile.primary_domain,
                "skills": profile.skills or [],
                "experience_level": profile.experience_level
            }
            
            scenario = await self.scenario_engine.generate_scenario(
                profile_data,
                "problem_solving"
            )
            
            # Store active scenario
            self.active_scenarios[interaction.user.id] = scenario
            
            # Create embed
            embed = discord.Embed(
                title=f"🎯 {scenario['title']}",
                description=scenario["description"],
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="Challenge",
                value=scenario["challenge"],
                inline=False
            )
            
            if "questions" in scenario:
                questions_text = "\n".join([f"• {q}" for q in scenario["questions"]])
                embed.add_field(
                    name="Guiding Questions",
                    value=questions_text,
                    inline=False
                )
            
            embed.add_field(
                name="What to do",
                value="Use `/answer [your response]` to submit your solution. Take your time!",
                inline=False
            )
            
            embed.set_footer(
                text=f"Domain: {scenario.get('domain', 'General')} | " +
                     f"Difficulty: {scenario.get('difficulty', 'Medium')}"
            )
            
            await interaction.followup.send(
                content="**New Scenario Started!**",
                embed=embed,
                ephemeral=True
            )
            
            # Also send to main channel if in DMs
            if isinstance(interaction.channel, discord.DMChannel):
                await interaction.user.send(
                    "I've started a new scenario for you. Check your DMs!"
                )
            
        except Exception as e:
            logger.error(f"Start scenario error: {e}")
            await interaction.followup.send(
                f"❌ Error starting scenario: {str(e)[:100]}",
                ephemeral=True
            )
    
    @app_commands.command(name="answer", description="Submit your answer to the current scenario")
    @app_commands.describe(response="Your detailed response to the scenario")
    async def answer_command(self, interaction: discord.Interaction, response: str):
        """Submit answer to current scenario"""
        
        await interaction.response.defer(ephemeral=True)
        
        if interaction.user.id not in self.active_scenarios:
            await interaction.followup.send(
                "You don't have an active scenario. Use `/start_scenario` first.",
                ephemeral=True
            )
            return
        
        try:
            scenario = self.active_scenarios[interaction.user.id]
            
            db = next(get_db())
            
            # Get user
            user = db.query(User).filter(
                User.discord_id == str(interaction.user.id)
            ).first()
            
            if not user:
                await interaction.followup.send(
                    "User not found. Please upload profile first.",
                    ephemeral=True
                )
                return
            
            # Get profile for context
            profile = db.query(Profile).filter(
                Profile.user_id == user.id
            ).order_by(Profile.created_at.desc()).first()
            
            profile_data = {}
            if profile:
                profile_data = {
                    "primary_domain": profile.primary_domain,
                    "experience_level": profile.experience_level
                }
            
            # Evaluate response
            evaluation = await self.evaluator.evaluate_response(
                scenario, response, profile_data
            )
            
            # Save result
            result = ScenarioResult(
                user_id=user.id,
                user_answer=response[:2000],  # Limit length
                evaluation=evaluation,
                scores=evaluation.get("skill_scores", {})
            )
            
            db.add(result)
            db.commit()
            
            # Clear active scenario
            del self.active_scenarios[interaction.user.id]
            
            # Create evaluation embed
            embed = discord.Embed(
                title="📝 Evaluation Results",
                color=discord.Color.gold()
            )
            
            embed.add_field(
                name="Overall Score",
                value=f"**{evaluation['overall_score']}/10**",
                inline=True
            )
            
            embed.add_field(
                name="AI Readiness",
                value=f"**{evaluation['ai_readiness_score']}/10**",
                inline=True
            )
            
            if "strengths" in evaluation and evaluation["strengths"]:
                strengths_text = "\n".join([f"✅ {s}" for s in evaluation["strengths"][:3]])
                embed.add_field(
                    name="Your Strengths",
                    value=strengths_text,
                    inline=False
                )
            
            if "areas_for_improvement" in evaluation and evaluation["areas_for_improvement"]:
                improvements_text = "\n".join([f"📝 {a}" for a in evaluation["areas_for_improvement"][:3]])
                embed.add_field(
                    name="Areas to Improve",
                    value=improvements_text,
                    inline=False
                )
            
            embed.add_field(
                name="Next Steps",
                value="Use `/generate_plan` to create a personalized development plan based on this evaluation.",
                inline=False
            )
            
            await interaction.followup.send(
                content="✅ **Scenario Completed!**",
                embed=embed,
                ephemeral=True
            )
            
            # Send detailed feedback in chunks if long
            feedback = evaluation.get("feedback", "")
            if feedback and len(feedback) > 1000:
                chunks = [feedback[i:i+1000] for i in range(0, len(feedback), 1000)]
                for chunk in chunks[1:]:  # First chunk sent with embed
                    await interaction.followup.send(
                        f"**Detailed Feedback (cont.):**\n{chunk}",
                        ephemeral=True
                    )
            
        except Exception as e:
            logger.error(f"Answer error: {e}")
            await interaction.followup.send(
                f"❌ Error evaluating response: {str(e)[:100]}",
                ephemeral=True
            )

async def setup(bot):
    await bot.add_cog(ScenarioCog(bot))
    logger.info("ScenarioCog loaded")