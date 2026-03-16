"""
Chat cog for contextual conversations
"""
import discord
from discord import app_commands
from discord.ext import commands
import logging
from typing import Optional

from models.profile import Profile
from database.database import get_db
from models.user import User
from services.conversation_service import ConversationService
from services.profile_analyzer import ProfileAnalyzer
import google.generativeai as genai
import os
import asyncio

logger = logging.getLogger(__name__)

class ChatCog(commands.Cog, name="Chat"):
    """Contextual chat commands with memory"""
    
    def __init__(self, bot):
        self.bot = bot
        self.conversation_service = ConversationService()
        self.profile_analyzer = ProfileAnalyzer()
        
        # Initialize Gemini
        self.gemini_key = os.getenv('GEMINI_API_KEY')
        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        else:
            self.model = None
    
    @app_commands.command(name="chat", description="Start a contextual conversation about AI and careers")
    @app_commands.describe(message="Your message to NuroSync")
    async def chat_command(self, interaction: discord.Interaction, message: str):
        """Contextual chat with conversation memory"""
        
        await interaction.response.defer()
        
        try:
            # Get or create conversation session
            session = self.conversation_service.get_or_create_session(str(interaction.user.id))
            
            # Add user message to history
            self.conversation_service.add_message(session.id, "user", message)
            
            # Get conversation context
            context_messages = self.conversation_service.get_conversation_context(session.id)
            
            # Get user profile for context
            db = next(get_db())
            user = db.query(User).filter(User.discord_id == str(interaction.user.id)).first()
            profile_context = ""
            
            if user:
                profile = db.query(Profile).filter(Profile.user_id == user.id).order_by(Profile.created_at.desc()).first()
                if profile:
                    profile_context = f"""
User Profile Context:
- Domain: {profile.primary_domain or 'Not specified'}
- Experience: {profile.experience_level or 'Not specified'}
- Skills: {', '.join(profile.skills[:5]) if profile.skills else 'Not specified'}
"""
            
            # Prepare system prompt with context
            system_prompt = f"""You are NuroSync, an AI career advisor specializing in AI's impact on employment and future skills.

{profile_context}

You are having a CONTINUOUS conversation. Remember what was discussed previously.
Your goal is to help users prepare for the future of work by:
1. Discussing AI trends in their field
2. Identifying skill gaps and opportunities
3. Providing actionable advice
4. Asking clarifying questions when needed

Be conversational, helpful, and focus on practical, actionable insights.
Keep responses concise but informative (2-3 paragraphs max)."""
            
            # Prepare messages for Gemini
            gemini_messages = [{"role": "system", "content": system_prompt}]
            gemini_messages.extend(context_messages)
            
            # Generate response
            if self.model:
                response = await self._generate_gemini_response(gemini_messages)
            else:
                response = self._generate_fallback_response(message, context_messages)
            
            # Add assistant response to history
            self.conversation_service.add_message(session.id, "assistant", response)
            
            # Update session title if it's a new conversation
            if session.message_count <= 2:
                new_title = self.conversation_service.generate_session_title(session.id)
                if new_title != session.title:
                    session.title = new_title
                    db = next(get_db())
                    db_session = db.query(ConversationSession).filter(ConversationSession.id == session.id).first()
                    if db_session:
                        db_session.title = new_title
                        db.commit()
            
            # Send response (handle Discord length limits)
            await self._send_long_message(interaction, response)
            
        except Exception as e:
            logger.error(f"Chat command error: {e}")
            await interaction.followup.send(f"❌ Error: {str(e)[:150]}", ephemeral=True)
    
    async def _generate_gemini_response(self, messages: list) -> str:
        """Generate response using Gemini"""
        try:
            # Convert messages to Gemini format
            gemini_formatted = []
            for msg in messages:
                # Gemini uses different role names
                role = "user" if msg["role"] in ["user", "system"] else "model"
                gemini_formatted.append({"role": role, "parts": [msg["content"]]})
            
            # Generate response
            response = await self.model.generate_content_async(gemini_formatted)
            return response.text
            
        except Exception as e:
            logger.error(f"Gemini error: {e}")
            return self._generate_fallback_response(messages[-1]["content"] if messages else "", [])
    
    def _generate_fallback_response(self, message: str, context: list) -> str:
        """Generate fallback response when Gemini is unavailable"""
        # Simple contextual responses
        context_text = ""
        if context:
            last_messages = context[-3:]  # Last 3 messages for context
            context_text = "\nPrevious context: " + " | ".join([f"{m['role']}: {m['content'][:50]}..." for m in last_messages])
        
        responses = [
            f"🤖 **NuroSync** (Context Mode):\n\nRegarding '{message[:50]}...'{context_text}\n\nI understand you're discussing this topic. For deeper analysis, consider uploading your profile with `/upload` to get personalized advice about AI's impact on your specific career path.",
            f"💭 **Continuing our conversation**:\n\nYou mentioned: '{message[:100]}'\n\nBased on our discussion, I'd recommend focusing on developing skills that complement AI rather than compete with it. What specific area of your work are you most concerned about with AI advancement?",
            f"🧠 **Contextual Response**:\n\n{message[:200]}\n\nThis is an important topic for career future-proofing. Have you considered how AI tools could augment your current workflow? For personalized scenarios, try `/start_scenario`."
        ]
        
        import random
        return random.choice(responses)
    
    async def _send_long_message(self, interaction: discord.Interaction, text: str):
        """Send long messages by splitting them"""
        if len(text) <= 2000:
            await interaction.followup.send(text)
        else:
            # Split into chunks
            chunks = [text[i:i+2000] for i in range(0, len(text), 2000)]
            for i, chunk in enumerate(chunks):
                if i == 0:
                    await interaction.followup.send(chunk)
                else:
                    await interaction.followup.send(chunk)
    
    @app_commands.command(name="newchat", description="Start a fresh conversation")
    async def newchat_command(self, interaction: discord.Interaction):
        """Start a new conversation session"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            # Close current active session
            db = next(get_db())
            user = db.query(User).filter(User.discord_id == str(interaction.user.id)).first()
            
            if user:
                active_sessions = db.query(ConversationSession).filter(
                    ConversationSession.user_id == user.id,
                    ConversationSession.is_active == True
                ).all()
                
                for session in active_sessions:
                    session.is_active = False
                
                db.commit()
            
            await interaction.followup.send(
                "🔄 **New conversation started!**\n\nI've cleared our previous chat context. "
                "What would you like to discuss about AI and your career?",
                ephemeral=True
            )
            
        except Exception as e:
            logger.error(f"Newchat error: {e}")
            await interaction.followup.send("❌ Error starting new chat.", ephemeral=True)
    
    @app_commands.command(name="history", description="View your recent conversations")
    async def history_command(self, interaction: discord.Interaction):
        """View conversation history"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            sessions = self.conversation_service.get_user_sessions(str(interaction.user.id), limit=5)
            
            if not sessions:
                await interaction.followup.send(
                    "📭 You haven't had any conversations yet. Start one with `/chat`!",
                    ephemeral=True
                )
                return
            
            embed = discord.Embed(
                title="📚 Your Conversation History",
                description="Recent conversations with NuroSync",
                color=discord.Color.blue()
            )
            
            for i, session in enumerate(sessions, 1):
                status = "🟢 Active" if session.is_active else "🔴 Closed"
                message_count = session.message_count or len(session.message_history)
                
                embed.add_field(
                    name=f"{i}. {session.title}",
                    value=f"Messages: {message_count} | Status: {status}\n"
                          f"Last: {session.last_updated.strftime('%Y-%m-%d %H:%M') if session.last_updated else 'N/A'}",
                    inline=False
                )
            
            embed.set_footer(text="Use /chat to continue or /newchat to start fresh")
            await interaction.followup.send(embed=embed, ephemeral=True)
            
        except Exception as e:
            logger.error(f"History error: {e}")
            await interaction.followup.send("❌ Error retrieving history.", ephemeral=True)
    
    @app_commands.command(name="context", description="See current conversation context")
    async def context_command(self, interaction: discord.Interaction):
        """See current conversation context"""
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            session = self.conversation_service.get_or_create_session(str(interaction.user.id))
            context = self.conversation_service.get_conversation_context(session.id, max_messages=5)
            
            if not context:
                await interaction.followup.send(
                    "No active conversation context. Start chatting with `/chat`!",
                    ephemeral=True
                )
                return
            
            embed = discord.Embed(
                title="🧠 Current Conversation Context",
                description=f"Session: {session.title}",
                color=discord.Color.purple()
            )
            
            # Show last few messages
            for i, msg in enumerate(context[-3:], 1):
                role_emoji = "👤" if msg["role"] == "user" else "🤖"
                embed.add_field(
                    name=f"{role_emoji} Message {i}",
                    value=f"**{msg['role'].title()}:** {msg['content'][:150]}...",
                    inline=False
                )
            
            embed.add_field(
                name="Session Info",
                value=f"Total Messages: {session.message_count}\n"
                      f"Active: {'Yes' if session.is_active else 'No'}",
                inline=False
            )
            
            await interaction.followup.send(embed=embed, ephemeral=True)
            
        except Exception as e:
            logger.error(f"Context error: {e}")
            await interaction.followup.send("❌ Error getting context.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(ChatCog(bot))
    logger.info("ChatCog loaded successfully")