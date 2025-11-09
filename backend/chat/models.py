"""
Database models for chat application.
Defines Conversation, Message, and ConversationMetadata models.
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class Conversation(models.Model):
    """
    Represents a conversation between a user and the AI.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('archived', 'Archived'),
        ('ended', 'Ended'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # AI-generated insights
    summary = models.TextField(blank=True, null=True)
    key_topics = models.JSONField(default=list, blank=True)
    sentiment_score = models.FloatField(null=True, blank=True)
    
    # Sharing and visibility
    is_public = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['-updated_at']),
        ]
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'
    
    def __str__(self):
        return f"{self.title} ({self.user.username})"
    
    def get_message_count(self):
        """Get total number of messages in this conversation."""
        return self.messages.count()
    
    def get_duration(self):
        """Get conversation duration in seconds."""
        if self.ended_at:
            return int((self.ended_at - self.created_at).total_seconds())
        return int((timezone.now() - self.created_at).total_seconds())


class Message(models.Model):
    """
    Represents a single message in a conversation.
    """
    SENDER_CHOICES = [
        ('user', 'User'),
        ('ai', 'AI'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Message features
    sentiment_score = models.FloatField(null=True, blank=True)
    is_bookmarked = models.BooleanField(default=False)
    reaction = models.CharField(max_length=50, blank=True, null=True)
    
    # Metadata for extensions
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender']),
            models.Index(fields=['is_bookmarked']),
        ]
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
    
    def __str__(self):
        return f"{self.get_sender_display()}: {self.content[:50]}..."


class ConversationMetadata(models.Model):
    """
    Stores metadata and analytics for conversations.
    """
    ANALYSIS_DEPTH_CHOICES = [
        ('basic', 'Basic'),
        ('detailed', 'Detailed'),
        ('comprehensive', 'Comprehensive'),
    ]
    
    conversation = models.OneToOneField(
        Conversation,
        on_delete=models.CASCADE,
        related_name='metadata',
        primary_key=True
    )
    duration_seconds = models.IntegerField(null=True, blank=True)
    message_count = models.IntegerField(default=0)
    avg_sentiment = models.FloatField(null=True, blank=True)
    tags = models.JSONField(default=list, blank=True)
    analysis_depth = models.CharField(
        max_length=20,
        choices=ANALYSIS_DEPTH_CHOICES,
        default='basic'
    )
    ai_model_used = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Conversation Metadata'
        verbose_name_plural = 'Conversation Metadata'
    
    def __str__(self):
        return f"Metadata for {self.conversation.title}"
    
    def update_stats(self):
        """Update statistics from conversation."""
        self.message_count = self.conversation.get_message_count()
        self.duration_seconds = self.conversation.get_duration()
        
        # Calculate average sentiment from messages
        messages = self.conversation.messages.filter(sentiment_score__isnull=False)
        if messages.exists():
            sentiments = messages.values_list('sentiment_score', flat=True)
            self.avg_sentiment = sum(sentiments) / len(sentiments)
        
        self.save()
