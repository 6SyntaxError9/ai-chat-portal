"""
Django admin configuration for chat models.
"""

from django.contrib import admin
from .models import Conversation, Message, ConversationMetadata


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'status', 'created_at', 'message_count_display']
    list_filter = ['status', 'created_at', 'is_public']
    search_fields = ['title', 'user__username', 'summary']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'title', 'description', 'user', 'status', 'is_public')
        }),
        ('AI Insights', {
            'fields': ('summary', 'key_topics', 'sentiment_score'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'ended_at'),
        }),
    )
    
    def message_count_display(self, obj):
        return obj.get_message_count()
    message_count_display.short_description = 'Messages'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'sender', 'content_preview', 'created_at', 'is_bookmarked']
    list_filter = ['sender', 'is_bookmarked', 'created_at']
    search_fields = ['content', 'conversation__title']
    readonly_fields = ['id', 'created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Message Information', {
            'fields': ('id', 'conversation', 'sender', 'content')
        }),
        ('Features', {
            'fields': ('sentiment_score', 'is_bookmarked', 'reaction', 'metadata'),
        }),
        ('Timestamps', {
            'fields': ('created_at',),
        }),
    )
    
    def content_preview(self, obj):
        return obj.content[:75] + '...' if len(obj.content) > 75 else obj.content
    content_preview.short_description = 'Content'


@admin.register(ConversationMetadata)
class ConversationMetadataAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'message_count', 'duration_seconds', 'avg_sentiment', 'analysis_depth']
    list_filter = ['analysis_depth', 'created_at']
    search_fields = ['conversation__title']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Statistics', {
            'fields': ('conversation', 'message_count', 'duration_seconds', 'avg_sentiment')
        }),
        ('Analysis', {
            'fields': ('analysis_depth', 'ai_model_used', 'tags'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
