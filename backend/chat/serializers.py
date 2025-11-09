"""
Serializers for chat models.
Handles data validation and conversion between JSON and Django models.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Conversation, Message, ConversationMetadata


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model."""
    
    sender_display = serializers.CharField(source='get_sender_display', read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 'sender_display', 'content',
            'sentiment_score', 'created_at', 'is_bookmarked', 'reaction', 'metadata'
        ]
        read_only_fields = ['id', 'created_at', 'sender_display']


class MessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating messages."""
    
    class Meta:
        model = Message
        fields = ['conversation', 'sender', 'content']
    
    def validate_sender(self, value):
        """Ensure sender is valid."""
        if value not in ['user', 'ai']:
            raise serializers.ValidationError("Sender must be 'user' or 'ai'")
        return value


class ConversationMetadataSerializer(serializers.ModelSerializer):
    """Serializer for ConversationMetadata model."""
    
    class Meta:
        model = ConversationMetadata
        fields = [
            'duration_seconds', 'message_count', 'avg_sentiment',
            'tags', 'analysis_depth', 'ai_model_used'
        ]


class ConversationListSerializer(serializers.ModelSerializer):
    """Serializer for listing conversations (lightweight)."""
    
    user = UserSerializer(read_only=True)
    message_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    duration = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'description', 'user', 'status', 'created_at',
            'updated_at', 'message_count', 'last_message', 'duration', 'is_public'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_message_count(self, obj):
        """Get total number of messages."""
        return obj.get_message_count()
    
    def get_last_message(self, obj):
        """Get the most recent message."""
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content[:100],
                'sender': last_msg.sender,
                'created_at': last_msg.created_at
            }
        return None
    
    def get_duration(self, obj):
        """Get conversation duration in seconds."""
        return obj.get_duration()


class ConversationDetailSerializer(serializers.ModelSerializer):
    """Serializer for detailed conversation view with all messages."""
    
    user = UserSerializer(read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    metadata = serializers.SerializerMethodField()
    message_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'description', 'user', 'created_at', 'ended_at',
            'updated_at', 'status', 'summary', 'key_topics', 'sentiment_score',
            'is_public', 'messages', 'metadata', 'message_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_metadata(self, obj):
        """Get conversation metadata if exists."""
        if hasattr(obj, 'metadata'):
            return ConversationMetadataSerializer(obj.metadata).data
        return None
    
    def get_message_count(self, obj):
        """Get total number of messages."""
        return obj.get_message_count()


class ConversationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new conversations."""
    
    class Meta:
        model = Conversation
        fields = ['title', 'description']
    
    def validate_title(self, value):
        """Ensure title is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Title cannot be empty")
        return value.strip()


class ConversationUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating conversations."""
    
    class Meta:
        model = Conversation
        fields = ['title', 'description', 'status', 'is_public']
    
    def validate_status(self, value):
        """Validate status transitions."""
        if self.instance and self.instance.status == 'ended' and value == 'active':
            raise serializers.ValidationError("Cannot reactivate an ended conversation")
        return value
