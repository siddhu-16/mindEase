from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError
import uuid


class Profile(models.Model):
    """User profile model with extended information"""
    
    USER_TYPES = [
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='patient')
    specialization = models.CharField(max_length=100, blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.user_type})"

    def clean(self):
        if self.user_type == 'doctor' and not self.specialization:
            raise ValidationError('Doctors must specify a specialization')

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Conversation(models.Model):
    """Chat conversation between user and doctor or AI"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="patient_conversations"
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="doctor_conversations", 
        null=True, 
        blank=True
    )
    title = models.CharField(max_length=200, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    started_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'
        ordering = ['-last_updated']
        unique_together = ['user', 'doctor']

    def __str__(self):
        if self.doctor:
            return f"Conversation {self.id} - {self.user.username} with Dr. {self.doctor.get_full_name()}"
        return f"Conversation {self.id} - {self.user.username} (AI Chat)"

    @property
    def message_count(self):
        return self.messages.count()

    @property
    def last_message(self):
        return self.messages.last()


class Message(models.Model):
    """Individual message in a conversation"""
    
    SENDER_CHOICES = [
        ('user', 'User'),
        ('bot', 'Bot'),
        ('doctor', 'Doctor'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name="messages"
    )
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    emotion_detected = models.CharField(max_length=50, blank=True, null=True)
    is_read = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender}: {self.text[:50]}..."

    def clean(self):
        if not self.text.strip():
            raise ValidationError('Message text cannot be empty')


class MoodLog(models.Model):
    """User mood tracking and emotional state logging"""
    
    EMOTION_CHOICES = [
        ('happy', 'Happy'),
        ('sad', 'Sad'),
        ('anxious', 'Anxious'),
        ('calm', 'Calm'),
        ('angry', 'Angry'),
        ('excited', 'Excited'),
        ('tired', 'Tired'),
        ('stressed', 'Stressed'),
        ('neutral', 'Neutral'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="mood_logs")
    mood_score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    emotion_label = models.CharField(max_length=50, choices=EMOTION_CHOICES)
    notes = models.TextField(blank=True, null=True)
    activities = models.JSONField(default=list, blank=True)  # List of activities done
    sleep_hours = models.DecimalField(
        max_digits=3, 
        decimal_places=1, 
        blank=True, 
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(24)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Mood Log'
        verbose_name_plural = 'Mood Logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.emotion_label} ({self.mood_score})"

    def clean(self):
        if self.mood_score < 0 or self.mood_score > 100:
            raise ValidationError('Mood score must be between 0 and 100')


class Activity(models.Model):
    """Wellness activities and exercises"""
    
    CATEGORY_CHOICES = [
        ('meditation', 'Meditation'),
        ('journaling', 'Journaling'),
        ('exercise', 'Exercise'),
        ('breathing', 'Breathing'),
        ('yoga', 'Yoga'),
        ('walking', 'Walking'),
        ('reading', 'Reading'),
        ('music', 'Music'),
        ('art', 'Art'),
        ('social', 'Social'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    duration_minutes = models.PositiveIntegerField(blank=True, null=True)
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
        ],
        default='beginner'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Activity'
        verbose_name_plural = 'Activities'
        ordering = ['category', 'title']

    def __str__(self):
        return f"{self.title} ({self.category})"


class UserActivity(models.Model):
    """User's completion of wellness activities"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_activities")
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    duration_actual = models.PositiveIntegerField(blank=True, null=True)  # Actual time spent
    notes = models.TextField(blank=True, null=True)
    mood_before = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        blank=True, 
        null=True
    )
    mood_after = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        blank=True, 
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
        ordering = ['-created_at']
        unique_together = ['user', 'activity', 'created_at']

    def __str__(self):
        status = "Completed" if self.completed else "Not Completed"
        return f"{self.user.username} - {self.activity.title} ({status})"

    def save(self, *args, **kwargs):
        if self.completed and not self.completed_at:
            self.completed_at = timezone.now()
        super().save(*args, **kwargs)


class CrisisFlag(models.Model):
    """Crisis detection and intervention tracking"""
    
    RISK_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="crisis_flags")
    risk_level = models.CharField(max_length=20, choices=RISK_LEVELS)
    triggered_by = models.TextField()
    action_taken = models.TextField(blank=True, null=True)
    intervention_required = models.BooleanField(default=False)
    emergency_contact_notified = models.BooleanField(default=False)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Crisis Flag'
        verbose_name_plural = 'Crisis Flags'
        ordering = ['-created_at']

    def __str__(self):
        return f"Crisis {self.risk_level} - {self.user.username}"

    def save(self, *args, **kwargs):
        if self.resolved and not self.resolved_at:
            self.resolved_at = timezone.now()
        super().save(*args, **kwargs)


class WellnessGoal(models.Model):
    """User's wellness and mental health goals"""
    
    GOAL_TYPES = [
        ('mood', 'Mood Improvement'),
        ('stress', 'Stress Reduction'),
        ('sleep', 'Better Sleep'),
        ('social', 'Social Connection'),
        ('physical', 'Physical Health'),
        ('mindfulness', 'Mindfulness'),
        ('productivity', 'Productivity'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wellness_goals")
    title = models.CharField(max_length=200)
    description = models.TextField()
    goal_type = models.CharField(max_length=50, choices=GOAL_TYPES)
    target_date = models.DateField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    progress = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Wellness Goal'
        verbose_name_plural = 'Wellness Goals'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"

    def save(self, *args, **kwargs):
        if self.is_completed and not self.completed_at:
            self.completed_at = timezone.now()
        super().save(*args, **kwargs)
