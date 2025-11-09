"""
API-specific serializers.
"""

from rest_framework import serializers


class QueryIntelligenceSerializer(serializers.Serializer):
    """Serializer for conversation intelligence queries."""
    
    query = serializers.CharField(
        max_length=500,
        required=True,
        help_text="Natural language query about past conversations"
    )
    date_range = serializers.DateField(
        required=False,
        allow_null=True,
        help_text="Filter conversations by date"
    )
    limit = serializers.IntegerField(
        default=5,
        min_value=1,
        max_value=20,
        help_text="Maximum number of results to return"
    )
    
    def validate_query(self, value):
        """Validate query is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Query cannot be empty")
        return value.strip()


class ConversationAnalyticsSerializer(serializers.Serializer):
    """Serializer for conversation analytics response."""
    
    total_messages = serializers.IntegerField()
    user_messages = serializers.IntegerField()
    ai_messages = serializers.IntegerField()
    duration_seconds = serializers.IntegerField()
    average_sentiment = serializers.FloatField()
    key_topics = serializers.ListField(child=serializers.CharField())
    summary = serializers.CharField(allow_null=True)
    sentiment_trend = serializers.ListField(
        child=serializers.DictField(),
        required=False
    )
