from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    Profile, Conversation, Message, MoodLog, 
    CrisisFlag, Activity, UserActivity, WellnessGoal
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'user_type', 'specialization', 'created_at']
    list_filter = ['user_type', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'specialization']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'user_type', 'specialization')
        }),
        ('Additional Details', {
            'fields': ('bio', 'avatar', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'doctor', 'message_count', 'is_active', 'started_at']
    list_filter = ['is_active', 'started_at', 'last_updated']
    search_fields = ['user__username', 'doctor__username']
    readonly_fields = ['started_at', 'last_updated', 'message_count']
    ordering = ['-last_updated']
    
    fieldsets = (
        ('Conversation Details', {
            'fields': ('user', 'doctor', 'title', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'last_updated'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'sender', 'text_preview', 'created_at', 'is_read']
    list_filter = ['sender', 'is_read', 'created_at']
    search_fields = ['text', 'conversation__user__username']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Message Preview'
    
    fieldsets = (
        ('Message Content', {
            'fields': ('conversation', 'sender', 'text', 'emotion_detected')
        }),
        ('Metadata', {
            'fields': ('is_read', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(MoodLog)
class MoodLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'emotion_label', 'mood_score', 'sleep_hours', 'created_at']
    list_filter = ['emotion_label', 'created_at', 'mood_score']
    search_fields = ['user__username', 'notes']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Mood Information', {
            'fields': ('user', 'mood_score', 'emotion_label', 'notes')
        }),
        ('Additional Data', {
            'fields': ('activities', 'sleep_hours')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CrisisFlag)
class CrisisFlagAdmin(admin.ModelAdmin):
    list_display = ['user', 'risk_level', 'intervention_required', 'resolved', 'created_at']
    list_filter = ['risk_level', 'intervention_required', 'resolved', 'created_at']
    search_fields = ['user__username', 'triggered_by']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Crisis Information', {
            'fields': ('user', 'risk_level', 'triggered_by')
        }),
        ('Intervention', {
            'fields': ('action_taken', 'intervention_required', 'emergency_contact_notified')
        }),
        ('Resolution', {
            'fields': ('resolved', 'resolved_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty_level', 'duration_minutes', 'is_active']
    list_filter = ['category', 'difficulty_level', 'is_active', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['category', 'title']
    
    fieldsets = (
        ('Activity Details', {
            'fields': ('title', 'description', 'category')
        }),
        ('Settings', {
            'fields': ('duration_minutes', 'difficulty_level', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity', 'completed', 'duration_actual', 'created_at']
    list_filter = ['completed', 'created_at', 'activity__category']
    search_fields = ['user__username', 'activity__title']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Activity Completion', {
            'fields': ('user', 'activity', 'completed', 'completed_at')
        }),
        ('Details', {
            'fields': ('duration_actual', 'notes', 'mood_before', 'mood_after')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(WellnessGoal)
class WellnessGoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'goal_type', 'progress', 'is_completed', 'target_date']
    list_filter = ['goal_type', 'is_completed', 'created_at']
    search_fields = ['user__username', 'title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Goal Information', {
            'fields': ('user', 'title', 'description', 'goal_type')
        }),
        ('Progress', {
            'fields': ('target_date', 'progress', 'is_completed', 'completed_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Customize admin site
admin.site.site_header = "MindEase Administration"
admin.site.site_title = "MindEase Admin"
admin.site.index_title = "Welcome to MindEase Administration"


