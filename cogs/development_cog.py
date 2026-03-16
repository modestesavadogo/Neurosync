"""
Development plan cog
"""
import discord
from discord import app_commands
from discord.ext import commands
import logging
from datetime import datetime, timedelta

from database.database import get_db
from models.user import User
from models.profile import Profile
from models.scenario import ScenarioResult
from services.plan_generator import PlanGenerator

logger = logging.getLogger(__name__)

class DevelopmentCog(commands.Cog):
    """Development plan commands"""
    
    def __init__(self, bot):
        self.bot = bot
        self.plan_generator = PlanGenerator()
    
    @app_commands.command(name="generate_plan", description="Generate a personalized development plan")
    async def generate_plan_command(self, interaction: discord.Interaction):
        """Generate development plan"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            db = next(get_db())
            
            # Get user
            user = db.query(User).filter(
                User.discord_id == str(interaction.user.id)
            ).first()
            
            if not user:
                await interaction.followup.send(
                    "Please upload your profile first with `/upload`.",
                    ephemeral=True
                )
                return
            
            # Get profile
            profile = db.query(Profile).filter(
                Profile.user_id == user.id
            ).order_by(Profile.created_at.desc()).first()
            
            if not profile:
                await interaction.followup.send(
                    "Please upload your profile first with `/upload`.",
                    ephemeral=True
                )
                return
            
            # Get scenario evaluations
            evaluations = db.query(ScenarioResult).filter(
                ScenarioResult.user_id == user.id
            ).order_by(ScenarioResult.completed_at.desc()).limit(5).all()
            
            # Prepare data
            profile_data = {
                "primary_domain": profile.primary_domain,
                "skills": profile.skills or [],
                "experience_level": profile.experience_level,
                "industry": profile.industry
            }
            
            eval_data = []
            for eval_obj in evaluations:
                if eval_obj.evaluation:
                    eval_data.append(eval_obj.evaluation)
            
            # Generate plan
            plan = await self.plan_generator.generate_plan(profile_data, eval_data)
            
            # Create main embed
            embed = discord.Embed(
                title=f"📈 {plan['plan_title']}",
                description=plan.get('overview', 'Your personalized development plan'),
                color=discord.Color.purple()
            )
            
            embed.add_field(
                name="Timeline",
                value=plan.get('timeline', '3 months'),
                inline=True
            )
            
            embed.add_field(
                name="Time Commitment",
                value=plan.get('estimated_time', '5-7 hours/week'),
                inline=True
            )
            
            # Add goals
            if 'goals' in plan and plan['goals']:
                goals_text = "\n".join([f"🎯 {goal}" for goal in plan['goals'][:5]])
                embed.add_field(
                    name="Key Goals",
                    value=goals_text,
                    inline=False
                )
            
            # Add AI preparation
            if 'ai_preparation' in plan and plan['ai_preparation']:
                ai_text = "\n".join([f"🤖 {step}" for step in plan['ai_preparation'][:3]])
                embed.add_field(
                    name="AI Preparation Steps",
                    value=ai_text,
                    inline=False
                )
            
            embed.set_footer(
                text=f"Generated for {profile_data['primary_domain'].title()} professionals"
            )
            
            await interaction.followup.send(
                content="✅ **Your Development Plan is Ready!**",
                embed=embed,
                ephemeral=True
            )
            
            # Send monthly breakdown
            if 'monthly_breakdown' in plan:
                await self._send_monthly_breakdown(interaction, plan['monthly_breakdown'])
            
            # Send success metrics
            if 'success_metrics' in plan and plan['success_metrics']:
                metrics_text = "\n".join([f"📊 {metric}" for metric in plan['success_metrics']])
                metrics_embed = discord.Embed(
                    title="Success Metrics",
                    description="How to measure your progress:",
                    color=discord.Color.blue()
                )
                metrics_embed.add_field(
                    name="Key Metrics",
                    value=metrics_text,
                    inline=False
                )
                
                await interaction.followup.send(
                    embed=metrics_embed,
                    ephemeral=True
                )
            
        except Exception as e:
            logger.error(f"Generate plan error: {e}")
            await interaction.followup.send(
                f"❌ Error generating plan: {str(e)[:100]}",
                ephemeral=True
            )
    
    async def _send_monthly_breakdown(self, interaction, breakdown):
        """Send monthly breakdown"""
        
        for month, data in breakdown.items():
            embed = discord.Embed(
                title=f"📅 {month.replace('month', 'Month ').title()}",
                color=discord.Color.green()
            )
            
            if 'focus_areas' in data and data['focus_areas']:
                focus_text = "\n".join([f"✨ {area}" for area in data['focus_areas']])
                embed.add_field(
                    name="Focus Areas",
                    value=focus_text,
                    inline=False
                )
            
            if 'actions' in data and data['actions']:
                actions_text = "\n".join([f"✅ {action}" for action in data['actions']])
                embed.add_field(
                    name="Key Actions",
                    value=actions_text,
                    inline=False
                )
            
            if 'learning_resources' in data and data['learning_resources']:
                resources_text = "\n".join([f"📚 {resource}" for resource in data['learning_resources'][:3]])
                embed.add_field(
                    name="Learning Resources",
                    value=resources_text,
                    inline=False
                )
            
            await interaction.followup.send(
                embed=embed,
                ephemeral=True
            )
    
    @app_commands.command(name="myprogress", description="View your learning progress")
    async def myprogress_command(self, interaction: discord.Interaction):
        """View progress overview"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            db = next(get_db())
            
            user = db.query(User).filter(
                User.discord_id == str(interaction.user.id)
            ).first()
            
            if not user:
                await interaction.followup.send(
                    "No profile found. Use `/upload` first.",
                    ephemeral=True
                )
                return
            
            # Get stats
            profile_count = db.query(Profile).filter(
                Profile.user_id == user.id
            ).count()
            
            scenario_count = db.query(ScenarioResult).filter(
                ScenarioResult.user_id == user.id
            ).count()
            
            # Get average score
            scenarios = db.query(ScenarioResult).filter(
                ScenarioResult.user_id == user.id
            ).all()
            
            total_score = 0
            for scenario in scenarios:
                if scenario.evaluation and 'overall_score' in scenario.evaluation:
                    total_score += scenario.evaluation['overall_score']
            
            avg_score = total_score / scenario_count if scenario_count > 0 else 0
            
            # Create progress embed
            embed = discord.Embed(
                title="📊 Your Learning Progress",
                color=discord.Color.blue()
            )
            
            embed.add_field(
                name="Profile Updates",
                value=str(profile_count),
                inline=True
            )
            
            embed.add_field(
                name="Scenarios Completed",
                value=str(scenario_count),
                inline=True
            )
            
            embed.add_field(
                name="Average Score",
                value=f"{avg_score:.1f}/10" if scenario_count > 0 else "N/A",
                inline=True
            )
            
            if scenario_count > 0:
                # Get latest scenario
                latest = db.query(ScenarioResult).filter(
                    ScenarioResult.user_id == user.id
                ).order_by(ScenarioResult.completed_at.desc()).first()
                
                if latest and latest.completed_at:
                    days_ago = (datetime.utcnow() - latest.completed_at).days
                    activity_text = f"{days_ago} days ago"
                    
                    if days_ago == 0:
                        activity_text = "Today"
                    elif days_ago == 1:
                        activity_text = "Yesterday"
                    
                    embed.add_field(
                        name="Latest Activity",
                        value=f"Scenario completed {activity_text}",
                        inline=False
                    )
            
            # Recommendations
            if scenario_count == 0:
                recommendation = "Start your first scenario with `/start_scenario`!"
            elif scenario_count < 3:
                recommendation = "Complete more scenarios to get better insights."
            elif avg_score < 7:
                recommendation = "Focus on areas for improvement from your evaluations."
            else:
                recommendation = "You're doing great! Consider more challenging scenarios."
            
            embed.add_field(
                name="Recommendation",
                value=recommendation,
                inline=False
            )
            
            await interaction.followup.send(embed=embed, ephemeral=True)
            
        except Exception as e:
            logger.error(f"Myprogress error: {e}")
            await interaction.followup.send(
                "❌ Error retrieving progress.",
                ephemeral=True
            )

async def setup(bot):
    await bot.add_cog(DevelopmentCog(bot))
    logger.info("DevelopmentCog loaded")