"""
User service for handling authentication and user management.
"""

import logging
from typing import Dict, Optional, Tuple
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import transaction

from ..models import Profile

logger = logging.getLogger(__name__)


class UserServiceError(Exception):
    """Custom exception for user service errors."""
    pass


class UserService:
    """Service for handling user operations and authentication."""
    
    @staticmethod
    def authenticate_user(email: str, password: str) -> Optional[User]:
        """
        Authenticate a user with email and password.
        
        Args:
            email: User's email address.
            password: User's password.
            
        Returns:
            User object if authentication successful, None otherwise.
        """
        try:
            user = authenticate(username=email, password=password)
            if user and user.is_active:
                logger.info(f"User {email} authenticated successfully")
                return user
            else:
                logger.warning(f"Authentication failed for user {email}")
                return None
        except Exception as e:
            logger.error(f"Authentication error for user {email}: {e}")
            return None

    @staticmethod
    def create_user(
        email: str, 
        password: str, 
        first_name: str, 
        user_type: str = 'patient',
        specialization: str = '',
        **extra_fields
    ) -> Tuple[User, Profile]:
        """
        Create a new user and profile.
        
        Args:
            email: User's email address.
            password: User's password.
            first_name: User's first name.
            user_type: Type of user ('patient' or 'doctor').
            specialization: Doctor's specialization (if applicable).
            **extra_fields: Additional user fields.
            
        Returns:
            Tuple of (User, Profile) objects.
            
        Raises:
            UserServiceError: If user creation fails.
        """
        try:
            with transaction.atomic():
                # Check if user already exists
                if User.objects.filter(username=email).exists():
                    raise UserServiceError("Email already registered")
                
                # Validate user type
                if user_type not in dict(Profile.USER_TYPES):
                    raise UserServiceError("Invalid user type")
                
                # Validate doctor specialization
                if user_type == 'doctor' and not specialization.strip():
                    raise UserServiceError("Doctors must specify a specialization")
                
                # Create user
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=first_name,
                    **extra_fields
                )
                
                # Create profile
                profile = Profile.objects.create(
                    user=user,
                    user_type=user_type,
                    specialization=specialization.strip() if user_type == 'doctor' else ''
                )
                
                logger.info(f"User {email} created successfully with type {user_type}")
                return user, profile
                
        except Exception as e:
            logger.error(f"Failed to create user {email}: {e}")
            raise UserServiceError(f"User creation failed: {str(e)}")

    @staticmethod
    def get_user_profile(user: User) -> Optional[Profile]:
        """
        Get user's profile.
        
        Args:
            user: User object.
            
        Returns:
            Profile object if exists, None otherwise.
        """
        try:
            return Profile.objects.get(user=user)
        except Profile.DoesNotExist:
            return None

    @staticmethod
    def update_user_profile(
        user: User, 
        **profile_data
    ) -> Profile:
        """
        Update user's profile.
        
        Args:
            user: User object.
            **profile_data: Profile fields to update.
            
        Returns:
            Updated Profile object.
            
        Raises:
            UserServiceError: If profile update fails.
        """
        try:
            profile = Profile.objects.get(user=user)
            
            # Update fields
            for field, value in profile_data.items():
                if hasattr(profile, field):
                    setattr(profile, field, value)
                else:
                    logger.warning(f"Invalid profile field: {field}")
            
            # Validate and save
            profile.full_clean()
            profile.save()
            
            logger.info(f"Profile updated for user {user.username}")
            return profile
            
        except Profile.DoesNotExist:
            raise UserServiceError("Profile not found")
        except ValidationError as e:
            raise UserServiceError(f"Profile validation failed: {e}")
        except Exception as e:
            logger.error(f"Failed to update profile for user {user.username}: {e}")
            raise UserServiceError(f"Profile update failed: {str(e)}")

    @staticmethod
    def get_doctors() -> list:
        """
        Get list of all doctors.
        
        Returns:
            List of doctor profiles.
        """
        try:
            doctors = Profile.objects.filter(
                user_type="doctor"
            ).select_related("user").order_by("user__first_name")
            
            return [
                {
                    "id": doc.user.id,
                    "username": doc.user.username,
                    "first_name": doc.user.first_name,
                    "last_name": doc.user.last_name,
                    "specialization": doc.specialization,
                    "bio": doc.bio,
                    "avatar": doc.avatar.url if doc.avatar else None,
                }
                for doc in doctors
            ]
            
        except Exception as e:
            logger.error(f"Failed to get doctors list: {e}")
            return []

    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User's ID.
            
        Returns:
            User object if exists, None otherwise.
        """
        try:
            return User.objects.get(id=user_id, is_active=True)
        except User.DoesNotExist:
            return None

    @staticmethod
    def validate_password(password: str) -> bool:
        """
        Validate password strength.
        
        Args:
            password: Password to validate.
            
        Returns:
            True if password is valid, False otherwise.
        """
        if len(password) < 8:
            return False
        
        # Add more validation rules as needed
        has_letter = any(c.isalpha() for c in password)
        has_digit = any(c.isdigit() for c in password)
        
        return has_letter and has_digit

    @staticmethod
    def change_password(user: User, new_password: str) -> bool:
        """
        Change user's password.
        
        Args:
            user: User object.
            new_password: New password.
            
        Returns:
            True if password changed successfully, False otherwise.
        """
        try:
            if not UserService.validate_password(new_password):
                raise UserServiceError("Password does not meet requirements")
            
            user.set_password(new_password)
            user.save()
            
            logger.info(f"Password changed for user {user.username}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to change password for user {user.username}: {e}")
            return False 