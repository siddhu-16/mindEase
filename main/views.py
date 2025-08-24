"""
Views for the MindEase application.
"""

import json
import logging
from datetime import date
from collections import defaultdict
import calendar

from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ValidationError

from .services.chat_service import ChatService, ChatServiceError
from .services.user_service import UserService, UserServiceError
from .models import Conversation, Message, MoodLog, CrisisFlag

logger = logging.getLogger(__name__)


def index(request):
    """Main index view."""
    if request.user.is_authenticated:
        return render(request, 'index.html')
    return redirect('auth')


def logout_view(request):
    """Logout view."""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("auth")


def auth_view(request):
    """Authentication view for login and signup."""
    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "login":
            return _handle_login(request)
        elif action == "signup":
            return _handle_signup(request)
        else:
            messages.error(request, "Invalid action specified.")
            return redirect('auth')
    
    return render(request, "auth.html")


def _handle_login(request):
    """Handle user login."""
    email = request.POST.get("email", "").strip()
    password = request.POST.get("password", "").strip()
    
    if not email or not password:
        messages.error(request, "Please enter both email and password.")
        return redirect('auth')
    
    try:
        user = UserService.authenticate_user(email, password)
        if user:
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect("index")
        else:
            messages.error(request, "Invalid email or password.")
            return redirect('auth')
    except Exception as e:
        logger.error(f"Login error for {email}: {e}")
        messages.error(request, "An error occurred during login. Please try again.")
        return redirect('auth')


def _handle_signup(request):
    """Handle user signup."""
    name = request.POST.get("full_name", "").strip()
    email = request.POST.get("email", "").strip()
    user_type = request.POST.get("user_type", "patient")
    specialization = request.POST.get("specialization", "").strip()
    password = request.POST.get("password", "")
    re_password = request.POST.get("re_password", "")
    
    # Validation
    if not all([name, email, password]):
        messages.error(request, "Please complete all required fields.")
        return redirect('auth')
    
    if password != re_password:
        messages.error(request, "Passwords do not match.")
        return redirect('auth')
    
    if not UserService.validate_password(password):
        messages.error(request, "Password must be at least 8 characters long and contain both letters and numbers.")
        return redirect('auth')
    
    try:
        user, profile = UserService.create_user(
            email=email,
            password=password,
            first_name=name,
            user_type=user_type,
            specialization=specialization
        )
        
        # Auto-login after signup
        auth_login(request, user)
        messages.success(request, f"Account created successfully! Welcome to MindEase, {user.first_name}!")
        return redirect("index")
        
    except UserServiceError as e:
        messages.error(request, str(e))
        return redirect('auth')
    except Exception as e:
        logger.error(f"Signup error for {email}: {e}")
        messages.error(request, "An error occurred during signup. Please try again.")
        return redirect('auth')


@login_required
def get_conversation(request, conv_id):
    """Get conversation by ID."""
    try:
        logger.info(f"Getting conversation {conv_id} for user: {request.user.username}")
        
        chat_service = ChatService(request.user)
        messages = chat_service.get_conversation_history(conv_id)
        
        logger.info(f"Retrieved {len(messages)} messages for conversation {conv_id}")
        
        return JsonResponse({
            "conversation_id": conv_id,
            "messages": messages
        })
        
    except ChatServiceError as e:
        logger.warning(f"ChatServiceError getting conversation {conv_id}: {e}")
        return JsonResponse({"error": str(e)}, status=404)
    except Exception as e:
        logger.error(f"Error getting conversation {conv_id}: {e}")
        return JsonResponse({"error": "Internal server error"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def chat_with_doctor(request,doctor_id):
    user = request.user
    try:
        conversation = Conversation.objects.get(user=user, doctor_id=doctor_id)
        messages = Message.objects.filter(conversation=conversation).order_by("timestamp")

        history = [
            {
                "sender": msg.sender,
                "message": msg.text,
                "timestamp": msg.timestamp.strftime("%H:%M")
            }
            for msg in messages
        ]

        return JsonResponse({"history": history})

    except Conversation.DoesNotExist:
        return JsonResponse({"history": []})  # No messages yet


@login_required
def get_doctors(request):
    """Get list of all doctors."""
    try:
        doctors = UserService.get_doctors()
        return JsonResponse({"doctors": doctors})
    except Exception as e:
        logger.error(f"Error getting doctors: {e}")
        return JsonResponse({"error": "Failed to retrieve doctors"}, status=500)


@csrf_exempt
@require_http_methods(["GET", "POST"])
@login_required
def api_chat(request):
    """Main chat API endpoint."""
    if request.method == "GET":
        return _handle_chat_get(request)
    elif request.method == "POST":
        return _handle_chat_post(request)
    
    return JsonResponse({"error": "Method not allowed"}, status=405)


def _handle_chat_get(request):
    """Handle GET request for chat initialization."""
    try:
        logger.info(f"Chat GET request from user: {request.user.username if request.user.is_authenticated else 'Anonymous'}")
        
        chat_service = ChatService(request.user)
        conversation = chat_service.get_or_create_today_conversation()
        
        logger.info(f"Retrieved conversation: {conversation.id} with {conversation.messages.count()} messages")
        
        return JsonResponse({
            "welcome_message": ChatService.WELCOME_MESSAGE.strip(),
            "conversation_id": str(conversation.id)
        })
        
    except Exception as e:
        logger.error(f"Error in chat GET: {e}")
        return JsonResponse({"error": "Failed to initialize chat"}, status=500)


def _handle_chat_post(request):
    """Handle POST request for chat messages."""
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
        conversation = payload.get("conversation", [])
        conv_id = payload.get("conversation_id")
        
        if not isinstance(conversation, list) or not conversation:
            return JsonResponse({"error": "conversation must be a non-empty list"}, status=400)
        
        # Get the last user message
        last_user_msg = conversation[-1].get("content", "")
        if not last_user_msg.strip():
            return JsonResponse({"error": "Message cannot be empty"}, status=400)
        
        # Process message through chat service
        chat_service = ChatService(request.user)
        response = chat_service.process_user_message(last_user_msg, conv_id)
        
        return JsonResponse(response)
        
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)
    except ChatServiceError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
        logger.error(f"Error in chat POST: {e}")
        return JsonResponse({"error": "Internal server error"}, status=500)


@login_required
def doctor_conversation_with_user(request, user_id):
    """Get doctor's conversation with a specific user."""
    try:
        # Verify the current user is a doctor
        if not hasattr(request.user, 'profile') or request.user.profile.user_type != 'doctor':
            return JsonResponse({"error": "Access denied"}, status=403)
        
        conversation = Conversation.objects.filter(
            user_id=user_id, 
            doctor=request.user
        ).first()
        
        if not conversation:
            return JsonResponse({"error": "Conversation not found"}, status=404)
        
        messages = conversation.messages.order_by("created_at")
        message_list = [
            {
                "sender": msg.sender,
                "text": msg.text,
                "timestamp": msg.created_at.isoformat()
            }
            for msg in messages
        ]
        
        return JsonResponse({
            "conversation_id": str(conversation.id),
            "messages": message_list
        })
        
    except Exception as e:
        logger.error(f"Error getting doctor conversation: {e}")
        return JsonResponse({"error": "Internal server error"}, status=500)


@login_required
def patient_dashboard(request):
    """Get patient dashboard data."""
    try:
        # Verify the current user is a patient
        if not hasattr(request.user, 'profile') or request.user.profile.user_type != 'patient':
            return JsonResponse({"error": "Access denied"}, status=403)
        
        # Get mood logs
        mood_logs = MoodLog.objects.filter(user=request.user)
        
        # Group by weekday
        mood_by_day = defaultdict(list)
        for log in mood_logs:
            weekday = log.created_at.strftime('%A')
            mood_by_day[weekday].append(log.mood_score)
        
        # Calculate averages
        mood_data = []
        for i in range(7):
            day_name = calendar.day_name[i]
            scores = mood_by_day.get(day_name, [])
            avg_score = sum(scores) / len(scores) if scores else 0
            mood_data.append({
                "day": day_name,
                "average": round(avg_score, 2)
            })
        
        return JsonResponse({'mood_data': mood_data})
        
    except Exception as e:
        logger.error(f"Error in patient dashboard: {e}")
        return JsonResponse({"error": "Failed to load dashboard data"}, status=500)


@login_required
def doctor_conversation_list(request):
    """Get list of users the doctor has conversations with."""
    try:
        # Verify the current user is a doctor
        if not hasattr(request.user, 'profile') or request.user.profile.user_type != 'doctor':
            return JsonResponse({"error": "Access denied"}, status=403)
        
        conversations = Conversation.objects.filter(
            doctor=request.user
        ).select_related("user").order_by("-last_updated")
        
        users = []
        for conv in conversations:
            last_message = conv.messages.last()
            users.append({
                "id": conv.user.id,
                "name": conv.user.get_full_name() or conv.user.username,
                "last_message": last_message.text if last_message else "",
                "last_updated": conv.last_updated.isoformat(),
            })
        
        return JsonResponse({"patients": users})
        
    except Exception as e:
        logger.error(f"Error getting doctor conversation list: {e}")
        return JsonResponse({"error": "Failed to load conversation list"}, status=500) 