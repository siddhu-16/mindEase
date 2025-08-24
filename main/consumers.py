"""
WebSocket consumers for real-time chat functionality.
"""

import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from .models import Conversation, Message

User = get_user_model()
logger = logging.getLogger(__name__)


class DoctorChatConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for doctor-patient chat."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.room_group_name = None
        self.other_user_id = None
        self.user = None

    async def connect(self):
        """Handle WebSocket connection."""
        try:
            self.other_user_id = self.scope["url_route"]["kwargs"]["doctor_id"]
            self.user = self.scope["user"]

            # if not self.user.is_authenticated:
            #     logger.warning(f"Unauthenticated user attempted to connect to WebSocket")
            #     await self.close()
            #     return

            # Create a unique room name for doctor-patient conversation
            users = sorted([str(self.user.id), str(self.other_user_id)])
            self.room_group_name = f"chat_{'_'.join(users)}"

            await self.channel_layer.group_add(self.room_group_name, self.channel_name)
            await self.accept()
            
            logger.info(f"User {self.user.username} connected to chat room {self.room_group_name}")
            
        except Exception as e:
            logger.error(f"Error in WebSocket connect: {e}")
            await self.close()

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        if self.room_group_name:
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
            logger.info(f"User {self.user.username if self.user else 'Unknown'} disconnected from {self.room_group_name}")

    async def receive(self, text_data):
        """Handle incoming WebSocket messages."""
        try:
            data = json.loads(text_data)
            message = data.get("message", "").strip()
            sender_role = data.get("sender", "user")

            if not message:
                await self.send(text_data=json.dumps({
                    "error": "Message cannot be empty"
                }))
                return

            # Save message to database
            await self.save_message(self.user.id, self.other_user_id, message, sender_role)

            # Broadcast to group
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message",
                    "message": message,
                    "sender": sender_role,
                    "sender_id": self.user.id,
                    "receiver_id": int(self.other_user_id),
                },
            )
            
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                "error": "Invalid JSON format"
            }))
        except Exception as e:
            logger.error(f"Error processing WebSocket message: {e}")
            await self.send(text_data=json.dumps({
                "error": "Internal server error"
            }))

    async def chat_message(self, event):
        """Send chat message to WebSocket."""
        await self.send(text_data=json.dumps({
            "message": event["message"],
            "sender": event["sender"],
            "sender_id": event["sender_id"],
            "receiver_id": event["receiver_id"],
        }))

    @database_sync_to_async
    def save_message(self, sender_id, other_user_id, text, sender_role):
        """
        Save message to database.
        
        Args:
            sender_id: ID of the message sender.
            other_user_id: ID of the other user in the conversation.
            text: Message text content.
            sender_role: Role of the sender (user, doctor, bot).
            
        Returns:
            Created Message object.
        """
        try:
            sender = User.objects.get(id=sender_id)
            other_user = User.objects.get(id=other_user_id)

            # Determine doctor and patient
            if hasattr(sender, 'profile') and sender.profile.user_type == "doctor":
                doctor = sender
                patient = other_user
            elif hasattr(other_user, 'profile') and other_user.profile.user_type == "doctor":
                doctor = other_user
                patient = sender
            else:
                # If neither is a doctor, create a regular conversation
                conversation, _ = Conversation.objects.get_or_create(
                    user=patient,
                    doctor=doctor if 'doctor' in locals() else None
                )
                return Message.objects.create(
                    conversation=conversation,
                    sender=sender_role,
                    text=text
                )

            # Create or get conversation between doctor and patient
            conversation, _ = Conversation.objects.get_or_create(
                user=patient,
                doctor=doctor,
                defaults={'title': f"Chat with Dr. {doctor.get_full_name() or doctor.username}"}
            )

            return Message.objects.create(
                conversation=conversation,
                sender=sender_role,
                text=text
            )
            
        except ObjectDoesNotExist as e:
            logger.error(f"User not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error saving message: {e}")
            raise
