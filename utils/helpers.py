"""
Utility functions
"""
import discord
from typing import Dict, Any

def create_profile_embed(analysis: Dict[str, Any], user: discord.User) -> discord.Embed:
    """Create an embed for profile analysis results"""
    
    embed = discord.Embed(
        title="🎯 Profile Analysis Complete",
        description=f"Analysis for {user.mention}",
        color=discord.Color.green()
    )
    
    if analysis.get('primary_domain'):
        embed.add_field(
            name="Primary Domain",
            value=analysis['primary_domain'].title(),
            inline=True
        )
    
    if analysis.get('experience_level'):
        embed.add_field(
            name="Experience Level",
            value=analysis['experience_level'].title(),
            inline=True
        )
    
    if analysis.get('skills'):
        skills = analysis['skills'][:8]
        embed.add_field(
            name="Identified Skills",
            value=', '.join(skills),
            inline=False
        )
    
    if analysis.get('strengths'):
        strengths = analysis['strengths'][:3]
        embed.add_field(
            name="Key Strengths",
            value='\n'.join([f"• {s}" for s in strengths]),
            inline=False
        )
    
    if analysis.get('improvement_areas'):
        improvements = analysis['improvement_areas'][:3]
        embed.add_field(
            name="Areas to Develop",
            value='\n'.join([f"📝 {area}" for area in improvements]),
            inline=False
        )
    
    embed.set_footer(text="Use /myprofile to view this anytime")
    
    return embed

def split_long_message(text: str, max_length: int = 1900) -> list:
    """Split long text into chunks for Discord messages"""
    if len(text) <= max_length:
        return [text]
    
    chunks = []
    while text:
        if len(text) <= max_length:
            chunks.append(text)
            break
        
        # Try to split at sentence end
        split_index = text.rfind('. ', 0, max_length)
        if split_index == -1:
            split_index = text.rfind(' ', 0, max_length)
            if split_index == -1:
                split_index = max_length
        
        chunks.append(text[:split_index + 1])
        text = text[split_index + 1:].lstrip()
    
    return chunks