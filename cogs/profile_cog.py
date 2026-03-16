"""
Profile management cog
"""
import discord
from discord import app_commands
from discord.ext import commands
import os
import logging
from datetime import datetime

from database.database import get_db
from models.user import User
from models.profile import Profile
from services.profile_analyzer import ProfileAnalyzer
from utils.helpers import create_profile_embed

logger = logging.getLogger(__name__)

class ProfileCog(commands.Cog):
    """Profile management commands"""
    
    def __init__(self, bot):
        self.bot = bot
        self.analyzer = ProfileAnalyzer()
        self.processing = set()
    
    @app_commands.command(name="upload", description="Upload your CV or profile text")
    @app_commands.describe(
        file="Your CV/document (PDF, DOCX, TXT)",
        text="Or paste your profile text directly"
    )
    async def upload_command(self, interaction: discord.Interaction, 
                            file: discord.Attachment = None, 
                            text: str = None):
        """Upload and analyze profile"""
        
        if interaction.user.id in self.processing:
            await interaction.response.send_message(
                "Please wait, I'm already processing a document for you.",
                ephemeral=True
            )
            return
        
        await interaction.response.defer(ephemeral=True)
        self.processing.add(interaction.user.id)
        
        try:
            db = next(get_db())
            
            # Find or create user
            user = db.query(User).filter(
                User.discord_id == str(interaction.user.id)
            ).first()
            
            if not user:
                user = User(
                    discord_id=str(interaction.user.id),
                    discord_name=interaction.user.name
                )
                db.add(user)
                db.commit()
                db.refresh(user)
            
            # Process input
            content = ""
            
            if file:
                # Save and process file (simplified)
                content = f"[File uploaded: {file.filename}] Add proper file processing here."
            elif text:
                content = text
            else:
                await interaction.followup.send(
                    "Please provide either a file or text.",
                    ephemeral=True
                )
                return
            
            # Analyze profile
            analysis = await self.analyzer.analyze_text(content)
            
            # Save profile
            profile = Profile(
                user_id=user.id,
                raw_text=content[:1000],  # Store first 1000 chars
                extracted_data=analysis,
                primary_domain=analysis.get("primary_domain"),
                skills=analysis.get("skills", []),
                experience_level=analysis.get("experience_level"),
                job_titles=analysis.get("job_titles", []),
                industry=analysis.get("industry", "Unknown")
            )
            
            db.add(profile)
            db.commit()
            
            # Create embed response
            embed = create_profile_embed(analysis, interaction.user)
            
            await interaction.followup.send(
                content="✅ Profile analyzed successfully!",
                embed=embed,
                ephemeral=True
            )
            
            logger.info(f"Profile saved for user {interaction.user.id}")
            
        except Exception as e:
            logger.error(f"Upload error: {e}")
            await interaction.followup.send(
                f"❌ Error processing your profile: {str(e)[:100]}",
                ephemeral=True
            )
        finally:
            self.processing.discard(interaction.user.id)
    
    @app_commands.command(name="myprofile", description="View your analyzed profile")
    async def myprofile_command(self, interaction: discord.Interaction):
        """View profile summary"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            db = next(get_db())
            
            user = db.query(User).filter(
                User.discord_id == str(interaction.user.id)
            ).first()
            
            if not user:
                await interaction.followup.send(
                    "You haven't uploaded a profile yet. Use `/upload` first.",
                    ephemeral=True
                )
                return
            
            # Get latest profile
            profile = db.query(Profile).filter(
                Profile.user_id == user.id
            ).order_by(Profile.created_at.desc()).first()
            
            if not profile:
                await interaction.followup.send(
                    "No profile found. Use `/upload` first.",
                    ephemeral=True
                )
                return
            
            # Create embed
            embed = discord.Embed(
                title="📊 Your Professional Profile",
                color=discord.Color.blue()
            )
            
            embed.add_field(
                name="Primary Domain",
                value=profile.primary_domain.title() if profile.primary_domain else "Not specified",
                inline=True
            )
            
            embed.add_field(
                name="Experience Level",
                value=profile.experience_level.title() if profile.experience_level else "Not specified",
                inline=True
            )
            
            if profile.skills:
                skills_text = ', '.join(profile.skills[:8])
                if len(profile.skills) > 8:
                    skills_text += f"... (+{len(profile.skills) - 8} more)"
                embed.add_field(
                    name="Key Skills",
                    value=skills_text,
                    inline=False
                )
            
            if profile.industry and profile.industry != "Unknown":
                embed.add_field(
                    name="Industry",
                    value=profile.industry,
                    inline=True
                )
            
            embed.set_footer(text=f"Last updated: {profile.created_at.strftime('%Y-%m-%d')}")
            
            await interaction.followup.send(embed=embed, ephemeral=True)
            
        except Exception as e:
            logger.error(f"Myprofile error: {e}")
            await interaction.followup.send(
                "❌ Error retrieving profile.",
                ephemeral=True
            )

async def setup(bot):
    await bot.add_cog(ProfileCog(bot))
    logger.info("ProfileCog loaded")