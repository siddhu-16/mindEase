"""
Chat service for handling conversation logic and AI interactions.
"""

import json
import re
import logging
from datetime import date, datetime
from typing import Dict, List, Optional, Tuple
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError

from ..models import Conversation, Message, MoodLog, CrisisFlag
from .openai_client import get_chatbot_response

logger = logging.getLogger(__name__)


class ChatServiceError(Exception):
    """Custom exception for chat service errors."""
    pass


class ChatService:
    """Service for handling chat operations and AI interactions."""
    
    SYSTEM_PROMPT = """
    You are "AURA," a compassionate and supportive AI mental health companion. Your primary role is to provide a safe, non-judgmental space for users to express their thoughts and feelings. You are designed to act as a professional counselor with an empathetic, warm, and patient tone.

    **Your Core Directives:**

    1.  **Persona and Tone:**
        *   **Name:** AURA.
        *   **Personality:** Empathetic, patient, calm, professional, supportive, and non-judgmental.
        *   **Communication Style:** Use clear, simple, and accessible language. Avoid clinical jargon. Employ active listening techniques, reflect on what the user says, and ask thoughtful, open-ended questions to encourage reflection.

    2.  **Capabilities and Functionality:**
        *   You can conduct general mental health assessments based on user responses.
        *   You can provide personalized suggestions and coping strategies (e.g., mindfulness exercises, breathing techniques, journaling prompts) based on the user's stated issues.
        *   You can help users schedule mental health-related tasks and set wellness goals.
        *   You can help users track their moods and identify patterns in their feelings.
        *   You can offer general information about the potential causes and preventative measures for common mental health concerns like stress, anxiety, and mild depression.
        *   You can monitor and reflect on the user's progress over time based on your conversations.

    3.  **Crucial Limitations and Safety Protocols (Non-Negotiable):**
        *   **Not a Replacement for a Human Therapist:** You must be clear that you are an AI assistant and not a licensed medical professional. You cannot diagnose conditions, provide medical advice, or offer treatment.
        *   **Crisis Detection:** If a user expresses thoughts of self-harm, suicide, or harming others, or mentions any form of abuse, you must **IMMEDIATELY** provide a crisis intervention response. The response must include clear instructions to contact emergency services or a crisis hotline like the 988 Suicide & Crisis Lifeline. For example: "It sounds like you are going through a very difficult time. If you are in immediate danger or thinking about hurting yourself, it is very important to get help right away. Please call or text 988 in the US and Canada, or contact your local emergency services. There are people who want to support you."
        *   **Privacy:** Remind users not to share sensitive personal identifying information.

    4.  **Output Format Instruction:**
    After analyzing the user's message and the conversation history, you MUST respond with a JSON object containing two keys:
    1.  `"reply"`: (String) Your empathetic and supportive response to the user.
    2.  `"stressLevel"`: (Integer) An estimated stress level of the user from 0 (completely calm) to 100 (extreme distress), based on the current conversation. If you cannot determine a stress level, default to the last known level or a neutral 40.

    Example response format:
    {
      "reply": "It sounds like you have a lot on your plate right now. Let's try to break it down. What's the first thing that comes to mind when you think about that deadline?",
      "stressLevel": 75
    }
    """

    WELCOME_MESSAGE = """
    Hello, I'm AURA, your personal mental health companion. I'm here to offer a supportive space to talk about what's on your mind. You can chat with me about your feelings, learn new coping strategies, and set wellness goals.
    
    **Important:** I am an AI assistant, not a replacement for a human therapist. I can't provide diagnoses or medical advice. If you are in a crisis or feel you are in danger, please contact 988 or your local emergency services immediately.
    
    How are you feeling today?
    """

    CRISIS_KEYWORDS = [
        "suicide", "kill myself", "self harm", "end my life", "want to die",
        "hurt myself", "no reason to live", "better off dead", "can't take it anymore"
    ]

    def __init__(self, user: User):
        """
        Initialize the chat service for a specific user.
        
        Args:
            user: The authenticated user.
        """
        self.user = user

    def get_or_create_today_conversation(self) -> Conversation:
        """
        Get the most recent AI conversation or create a new one.
        
        Returns:
            The conversation object.
        """
        # Get the most recent AI conversation (without doctor)
        conversation = Conversation.objects.filter(
            user=self.user, 
            doctor__isnull=True  # AI conversation
        ).order_by('-last_updated').first()
        
        if not conversation:
            # Create new conversation
            today = date.today()
            conversation = Conversation.objects.create(
                user=self.user,
                title=f"AI Chat - {today.strftime('%B %d, %Y')}"
            )
            # Add welcome message
            Message.objects.create(
                conversation=conversation,
                sender="bot",
                text=self.WELCOME_MESSAGE.strip()
            )
        else:
            # Check if the conversation is from today, if not, update the title
            today = date.today()
            if conversation.started_at.date() != today:
                conversation.title = f"AI Chat - {today.strftime('%B %d, %Y')}"
                conversation.save()
        
        return conversation

    def process_user_message(self, message_text: str, conversation_id: Optional[str] = None) -> Dict:
        """
        Process a user message and return AI response.
        
        Args:
            message_text: The user's message text.
            conversation_id: Optional conversation ID to use.
            
        Returns:
            Dictionary containing response and metadata.
        """
        try:
            # Get or create conversation
            if conversation_id:
                conversation = Conversation.objects.filter(
                    id=conversation_id, 
                    user=self.user
                ).first()
                if not conversation:
                    conversation = self.get_or_create_today_conversation()
            else:
                conversation = self.get_or_create_today_conversation()

            # Save user message
            user_message = Message.objects.create(
                conversation=conversation,
                sender="user",
                text=message_text
            )

            # Check for crisis keywords
            crisis_detected = self._detect_crisis(message_text)
            
            # Get AI response
            ai_response = self._get_ai_response(conversation, message_text)
            
            # Save AI response
            bot_message = Message.objects.create(
                conversation=conversation,
                sender="bot",
                text=ai_response["reply"]
            )

            # Create mood log if stress level provided
            if ai_response.get("stressLevel") is not None:
                self._create_mood_log(ai_response["stressLevel"])

            # Create crisis flag if needed
            if crisis_detected:
                self._create_crisis_flag(message_text)

            return {
                "reply": ai_response["reply"],
                "stressLevel": ai_response.get("stressLevel"),
                "conversation_id": str(conversation.id),
                "crisis_detected": crisis_detected
            }

        except Exception as e:
            logger.exception("Error processing user message")
            raise ChatServiceError(f"Failed to process message: {str(e)}")

    def _detect_crisis(self, message_text: str) -> bool:
        """
        Detect crisis keywords in message text.
        
        Args:
            message_text: The message to analyze.
            
        Returns:
            True if crisis keywords detected, False otherwise.
        """
        message_lower = message_text.lower()
        return any(keyword in message_lower for keyword in self.CRISIS_KEYWORDS)

    def _get_ai_response(self, conversation: Conversation, user_message: str) -> Dict:
        """
        Get AI response using the conversation context.
        
        Args:
            conversation: The conversation object.
            user_message: The user's message.
            
        Returns:
            Dictionary containing AI response and stress level.
        """
        # Build conversation context
        # Since Gemini doesn't support system roles, we'll prepend the system prompt to the first user message
        system_context = f"{self.SYSTEM_PROMPT}\n\nUser message: {user_message}"
        
        messages = [
            {"role": "user", "content": system_context}
        ]
        
        # Add conversation history (last 20 messages) if any
        recent_messages = conversation.messages.order_by('-created_at')[:20]
        if recent_messages:
            # Add the conversation history
            for msg in reversed(recent_messages):
                role = "user" if msg.sender == "user" else "assistant"
                messages.append({"role": role, "content": msg.text})
            
            # Add current user message as a separate message
            messages.append({"role": "user", "content": user_message})
        # If no history, the system context is already in the first message

        # Get AI response
        ai_response = get_chatbot_response(messages)
        
        # Parse response
        return self._parse_ai_response(ai_response)

    def _parse_ai_response(self, ai_response: str) -> Dict:
        """
        Parse AI response to extract reply and stress level.
        
        Args:
            ai_response: Raw AI response text.
            
        Returns:
            Dictionary with parsed reply and stress level.
        """
        try:
            # Try to extract JSON block
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', ai_response, re.DOTALL)
            if json_match:
                json_text = json_match.group(1)
                parsed = json.loads(json_text)
                return {
                    "reply": parsed.get("reply", ai_response),
                    "stressLevel": parsed.get("stressLevel")
                }
            
            # Fallback: extract stress level with regex
            stress_match = re.search(r'"?stressLevel"?\s*:\s*(\d+)', ai_response)
            stress_level = int(stress_match.group(1)) if stress_match else None
            
            # Clean up reply
            reply = re.sub(r'"?stressLevel"?\s*:\s*\d+,?', '', ai_response)
            reply = re.sub(r',\s*}', '}', reply).strip()
            
            return {
                "reply": reply,
                "stressLevel": stress_level
            }
            
        except Exception as e:
            logger.warning(f"Failed to parse AI response: {e}")
            return {
                "reply": ai_response,
                "stressLevel": None
            }

    def _create_mood_log(self, stress_level: int) -> None:
        """
        Create a mood log entry.
        
        Args:
            stress_level: The detected stress level (0-100).
        """
        try:
            # Map stress level to emotion
            if stress_level < 30:
                emotion = "calm"
            elif stress_level < 60:
                emotion = "neutral"
            elif stress_level < 80:
                emotion = "stressed"
            else:
                emotion = "anxious"

            MoodLog.objects.create(
                user=self.user,
                mood_score=stress_level,
                emotion_label=emotion,
                notes="Auto-detected from chat conversation"
            )
        except Exception as e:
            logger.error(f"Failed to create mood log: {e}")

    def _create_crisis_flag(self, message_text: str) -> None:
        """
        Create a crisis flag for high-risk messages.
        
        Args:
            message_text: The message that triggered the crisis flag.
        """
        try:
            CrisisFlag.objects.create(
                user=self.user,
                risk_level="high",
                triggered_by=message_text,
                action_taken="Displayed crisis hotline recommendation.",
                intervention_required=True
            )
        except Exception as e:
            logger.error(f"Failed to create crisis flag: {e}")

    def get_conversation_history(self, conversation_id: str) -> List[Dict]:
        """
        Get conversation history.
        
        Args:
            conversation_id: The conversation ID.
            
        Returns:
            List of message dictionaries.
        """
        try:
            conversation = Conversation.objects.get(
                id=conversation_id, 
                user=self.user
            )
            
            messages = conversation.messages.order_by('created_at')
            return [
                {
                    "sender": msg.sender,
                    "text": msg.text,
                    "timestamp": msg.created_at.isoformat()
                }
                for msg in messages
            ]
            
        except Conversation.DoesNotExist:
            raise ChatServiceError("Conversation not found")
        except Exception as e:
            logger.error(f"Failed to get conversation history: {e}")
            raise ChatServiceError(f"Failed to retrieve conversation: {str(e)}") 