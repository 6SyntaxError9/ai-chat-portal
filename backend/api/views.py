"""
REST API views for conversation and message management.
"""

import logging
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q, Count, Avg
from chat.models import Conversation, Message, ConversationMetadata
from chat.serializers import (
    ConversationListSerializer,
    ConversationDetailSerializer,
    ConversationCreateSerializer,
    ConversationUpdateSerializer,
    MessageSerializer,
    MessageCreateSerializer,
)
from .serializers import (
    QueryIntelligenceSerializer,
    ConversationAnalyticsSerializer,
)


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate

# Add this NEW view at the top of the file
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    Handle user login and return authentication token.
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': 'Username and password required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Try to authenticate
    user = authenticate(username=username, password=password)
    
    if user is not None:
        # Get or create token
        token, created = Token.objects.get_or_create(user=user)
        
        logger.info(f"✅ User {username} logged in successfully")
        
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
            }
        })
    else:
        logger.warning(f"❌ Failed login attempt for user: {username}")
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )



logger = logging.getLogger(__name__)


class ConversationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing conversations.
    Provides CRUD operations and additional actions.
    """
    # permission_classes = [permissions.IsAuthenticated]
    permission_classes = [permissions.AllowAny]  # Allow for development
    
    def get_queryset(self):
        """Get conversations for current user."""
         # For development: return all conversations
        return Conversation.objects.all().prefetch_related('messages')
    
        # return Conversation.objects.filter(user=self.request.user).prefetch_related('messages')
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return ConversationDetailSerializer
        elif self.action == 'create':
            return ConversationCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return ConversationUpdateSerializer
        return ConversationListSerializer
        # if self.action == 'retrieve':
        #     return ConversationDetailSerializer
        # elif self.action == 'create':
        #     return ConversationCreateSerializer
        # elif self.action in ['update', 'partial_update']:
        #     return ConversationUpdateSerializer
        # return ConversationListSerializer
    
    def perform_create(self, serializer):
        """Create conversation and associated metadata."""
        # Get or create a default user for development
        from django.contrib.auth.models import User
        user, _ = User.objects.get_or_create(
            username='testuser',
            defaults={'email': 'test@example.com'}
        )
        conversation = serializer.save(user=user)
        ConversationMetadata.objects.create(conversation=conversation)
        logger.info(f"✅ Created conversation: {conversation.id} for user: {user.username}")


        # conversation = serializer.save(user=self.request.user)
        # ConversationMetadata.objects.create(conversation=conversation)
        # logger.info(f"Created conversation: {conversation.id} for user: {self.request.user.username}")
    
    def destroy(self, request, *args, **kwargs):
        """Delete conversation."""
        conversation = self.get_object()
        conversation_id = conversation.id
        conversation.delete()
        logger.info(f"Deleted conversation: {conversation_id}")
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'])
    def end_conversation(self, request, pk=None):
        """
        End conversation and trigger AI analysis.
        Generates summary, extracts topics, and calculates sentiment.
        """
        conversation = self.get_object()
        
        if conversation.status != 'active':
            return Response(
                {'error': 'Conversation is not active'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from ai_module.conversation_analyzer import ConversationAnalyzer
            
            # Get all messages
            messages = conversation.messages.all().values('sender', 'content', 'created_at')
            messages_list = list(messages)
            
            if not messages_list:
                return Response(
                    {'error': 'Cannot end conversation with no messages'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            analyzer = ConversationAnalyzer()
            
            # Generate summary
            logger.info(f"Generating summary for conversation: {conversation.id}")
            summary = analyzer.generate_summary(messages_list)
            
            # Extract topics
            logger.info(f"Extracting topics for conversation: {conversation.id}")
            topics = analyzer.extract_key_topics(messages_list)
            
            # Calculate average sentiment
            logger.info(f"Analyzing sentiment for conversation: {conversation.id}")
            sentiments = []
            for msg in messages_list:
                if msg['sender'] == 'user':
                    sentiment = analyzer.analyze_sentiment(msg['content'])
                    sentiments.append(sentiment)
            
            avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
            
            # Update conversation
            conversation.summary = summary
            conversation.key_topics = topics
            conversation.sentiment_score = round(avg_sentiment, 2)
            conversation.status = 'ended'
            conversation.ended_at = timezone.now()
            conversation.save()
            
            # Update metadata
            if hasattr(conversation, 'metadata'):
                conversation.metadata.update_stats()
            
            logger.info(f"Ended conversation: {conversation.id}")
            
            return Response(ConversationDetailSerializer(conversation).data)
        
        except Exception as e:
            logger.error(f"Failed to end conversation {conversation.id}: {str(e)}")
            return Response(
                {'error': f'Failed to end conversation: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def query_intelligence(self, request):
        """
        Query AI about past conversations using semantic search.
        """
        serializer = QueryIntelligenceSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        query = serializer.validated_data['query']
        limit = serializer.validated_data.get('limit', 5)
        
        try:
            from ai_module.semantic_search import SemanticSearchEngine
            
            # Get ended conversations
            conversations = self.get_queryset().filter(status='ended')
            
            if not conversations.exists():
                return Response({
                    'query': query,
                    'results': [],
                    'message': 'No ended conversations found'
                })
            
            search_engine = SemanticSearchEngine()
            
            # Prepare conversation data
            conv_data = []
            for conv in conversations:
                messages = conv.messages.all()
                conv_data.append({
                    'id': str(conv.id),
                    'title': conv.title,
                    'summary': conv.summary or '',
                    'messages': [msg.content for msg in messages]
                })
            
            # Perform semantic search
            results = search_engine.search_conversations(query, conv_data, top_k=limit)
            
            # Format response
            response_data = {
                'query': query,
                'results': [
                    {
                        'conversation_id': conv_id,
                        'similarity_score': float(score),
                        'conversation': ConversationDetailSerializer(
                            Conversation.objects.get(id=conv_id)
                        ).data
                    }
                    for conv_id, score in results
                ]
            }
            
            return Response(response_data)
        
        except Exception as e:
            logger.error(f"Query intelligence failed: {str(e)}")
            return Response(
                {'error': f'Query failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        """Get detailed analytics for a conversation."""
        conversation = self.get_object()
        
        messages = conversation.messages.all()
        user_messages = messages.filter(sender='user')
        ai_messages = messages.filter(sender='ai')
        
        # Calculate sentiment trend
        sentiment_trend = []
        for msg in messages.filter(sentiment_score__isnull=False):
            sentiment_trend.append({
                'timestamp': msg.created_at.isoformat(),
                'score': msg.sentiment_score,
                'sender': msg.sender
            })
        
        analytics_data = {
            'total_messages': messages.count(),
            'user_messages': user_messages.count(),
            'ai_messages': ai_messages.count(),
            'duration_seconds': conversation.get_duration(),
            'average_sentiment': conversation.sentiment_score or 0.0,
            'key_topics': conversation.key_topics or [],
            'summary': conversation.summary,
            'sentiment_trend': sentiment_trend
        }
        
        serializer = ConversationAnalyticsSerializer(analytics_data)
        return Response(serializer.data)


class MessageViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing messages.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MessageSerializer
    
    def get_queryset(self):
        """Get messages filtered by conversation."""
        conversation_id = self.request.query_params.get('conversation_id')
        queryset = Message.objects.select_related('conversation')
        
        if conversation_id:
            # Verify user has access to conversation
            queryset = queryset.filter(
                conversation_id=conversation_id,
                conversation__user=self.request.user
            )
        else:
            # Return messages from user's conversations
            queryset = queryset.filter(conversation__user=self.request.user)
        
        return queryset.order_by('created_at')
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer
    
    @action(detail=True, methods=['post'])
    def bookmark(self, request, pk=None):
        """Toggle bookmark status for a message."""
        message = self.get_object()
        message.is_bookmarked = not message.is_bookmarked
        message.save()
        logger.info(f"Toggled bookmark for message: {message.id}")
        return Response(MessageSerializer(message).data)
    
    @action(detail=True, methods=['post'])
    def react(self, request, pk=None):
        """Add or update reaction to a message."""
        message = self.get_object()
        reaction = request.data.get('reaction', '')
        
        if len(reaction) > 50:
            return Response(
                {'error': 'Reaction too long'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        message.reaction = reaction
        message.save()
        logger.info(f"Added reaction to message: {message.id}")
        return Response(MessageSerializer(message).data)
