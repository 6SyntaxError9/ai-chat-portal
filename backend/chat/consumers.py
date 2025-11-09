"""
WebSocket consumer with FULL DATABASE PERSISTENCE.
Production-ready with proper error handling.
"""

import json
import asyncio
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Conversation, Message

logger = logging.getLogger(__name__)


class ChatConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time chat with database persistence.
    """
    
    async def connect(self):
        """Handle WebSocket connection."""
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.conversation_group_name = f'chat_{self.conversation_id}'
        
        logger.info(f"📞 Connection attempt for conversation: {self.conversation_id}")
        
        # For development: Accept all connections
        # In production: Add authentication check here
        
        # Verify conversation exists
        conversation_exists = await self.check_conversation_exists()
        if not conversation_exists:
            logger.error(f"❌ Conversation {self.conversation_id} not found")
            await self.close(code=4004)
            return
        
        # Join conversation group
        await self.channel_layer.group_add(
            self.conversation_group_name,
            self.channel_name
        )
        
        await self.accept()
        logger.info(f"✅ WebSocket connected: {self.conversation_group_name}")
        
        # Send connection confirmation
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to chat',
            'conversation_id': self.conversation_id
        }))
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        logger.info(f"👋 Disconnecting: {self.conversation_group_name} (Code: {close_code})")
        
        # Leave conversation group
        await self.channel_layer.group_discard(
            self.conversation_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle incoming messages from WebSocket."""
        try:
            data = json.loads(text_data)
            message_type = data.get('type', 'message')
            
            logger.info(f"📨 Received type: {message_type}")
            
            if message_type == 'message':
                await self.handle_chat_message(data)
            elif message_type == 'typing':
                await self.handle_typing_indicator(data)
            else:
                await self.send_error("Unknown message type")
        
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON decode error: {e}")
            await self.send_error("Invalid JSON format")
        except Exception as e:
            logger.error(f"❌ Error in receive: {str(e)}", exc_info=True)
            await self.send_error(f"Server error: {str(e)}")
    
    async def handle_chat_message(self, data):
        """Handle incoming chat messages - SAVE TO DATABASE."""
        user_message = data.get('message', '').strip()
        
        if not user_message:
            await self.send_error("Message cannot be empty")
            return
        
        logger.info(f"💬 Processing message: {user_message[:50]}...")
        
        try:
            # ✅ SAVE USER MESSAGE TO DATABASE
            message_obj = await self.save_message('user', user_message)
            logger.info(f"✅ Saved user message to DB: {message_obj.id}")
            
            # Broadcast user message to group
            await self.channel_layer.group_send(
                self.conversation_group_name,
                {
                    'type': 'chat_message',
                    'message': {
                        'id': str(message_obj.id),
                        'sender': 'user',
                        'content': user_message,
                        'timestamp': message_obj.created_at.isoformat(),
                    }
                }
            )
            
            logger.info("✅ User message broadcasted, generating AI response...")
            
            # Generate AI response
            await self.generate_ai_response(user_message)
        
        except Exception as e:
            logger.error(f"❌ Error handling message: {str(e)}", exc_info=True)
            await self.send_error(f"Failed to process message: {str(e)}")
    
    async def handle_typing_indicator(self, data):
        """Handle typing indicator."""
        is_typing = data.get('is_typing', False)
        
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'typing_indicator',
                'is_typing': is_typing,
                'user': 'user'
            }
        )
    
    async def generate_ai_response(self, user_message):
        """Generate AI response with conversation context."""
        try:
            from ai_module.llm_client import LMStudioClient
            
            llm_client = LMStudioClient()
            
            # ✅ CHECK IF LM STUDIO IS AVAILABLE
            is_available = await asyncio.to_thread(llm_client.check_server_status)
            
            if not is_available:
                logger.warning("⚠️ LM Studio not available, using fallback")
                ai_response = (
                    f"I received your message: '{user_message}'. "
                    f"However, LM Studio is not running. Please start LM Studio on port 1234 to get AI responses."
                )
            else:
                # ✅ GET CONVERSATION HISTORY FROM DATABASE
                messages = await self.get_conversation_history()
                logger.info(f"📚 Loaded {len(messages)} messages from conversation history")
                
                # Format messages for LLM with context
                formatted_messages = [
                    {
                        "role": "system",
                        "content": "You are a helpful, friendly AI assistant. Provide clear, concise, and informative responses. Remember the conversation context and refer back to previous messages when relevant."
                    },
                ]
                
                # ✅ ADD CONVERSATION HISTORY (last 15 messages for context)
                for msg in messages[-15:]:
                    role = "assistant" if msg['sender'] == 'ai' else 'user'
                    formatted_messages.append({
                        "role": role,
                        "content": msg['content']
                    })
                
                # Add current user message
                formatted_messages.append({
                    "role": "user",
                    "content": user_message
                })
                
                logger.info(f"🤖 Calling LM Studio with {len(formatted_messages)} messages...")
                
                # Get AI response
                response = await asyncio.to_thread(
                    llm_client.chat_completion,
                    formatted_messages,
                    temperature=0.7,
                    max_tokens=500
                )
                
                ai_response = response['choices'][0]['message']['content']
                logger.info(f"✅ AI response generated: {len(ai_response)} chars")
            
            # ✅ SAVE AI MESSAGE TO DATABASE
            ai_message_obj = await self.save_message('ai', ai_response)
            logger.info(f"✅ Saved AI message to DB: {ai_message_obj.id}")
            
            # Broadcast AI response to group
            await self.channel_layer.group_send(
                self.conversation_group_name,
                {
                    'type': 'chat_message',
                    'message': {
                        'id': str(ai_message_obj.id),
                        'sender': 'ai',
                        'content': ai_response,
                        'timestamp': ai_message_obj.created_at.isoformat(),
                    }
                }
            )
            
            logger.info("✅ AI response broadcasted successfully")
        
        except Exception as e:
            logger.error(f"❌ Error generating AI response: {str(e)}", exc_info=True)
            
            # Send fallback error message
            error_response = (
                "I'm having trouble generating a response. "
                "Please make sure LM Studio is running on port 1234 and try again."
            )
            
            # Save error message too
            try:
                ai_message_obj = await self.save_message('ai', error_response)
                
                await self.channel_layer.group_send(
                    self.conversation_group_name,
                    {
                        'type': 'chat_message',
                        'message': {
                            'id': str(ai_message_obj.id),
                            'sender': 'ai',
                            'content': error_response,
                            'timestamp': ai_message_obj.created_at.isoformat(),
                        }
                    }
                )
            except Exception as save_error:
                logger.error(f"❌ Failed to save error message: {save_error}")
    
    async def chat_message(self, event):
        """Receive message from group and send to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message']
        }))
    
    async def typing_indicator(self, event):
        """Send typing indicator to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'is_typing': event['is_typing'],
            'user': event.get('user', 'user')
        }))
    
    async def send_error(self, error_message):
        """Send error message to WebSocket."""
        logger.error(f"Sending error to client: {error_message}")
        await self.send(text_data=json.dumps({
            'type': 'error',
            'error': error_message
        }))
    
    @database_sync_to_async
    def check_conversation_exists(self):
        """Check if conversation exists in database."""
        try:
            return Conversation.objects.filter(id=self.conversation_id).exists()
        except Exception as e:
            logger.error(f"Error checking conversation: {e}")
            return False
    
    @database_sync_to_async
    def save_message(self, sender, content):
        """✅ SAVE MESSAGE TO DATABASE - CRITICAL FUNCTION."""
        try:
            conversation = Conversation.objects.get(id=self.conversation_id)
            message = Message.objects.create(
                conversation=conversation,
                sender=sender,
                content=content
            )
            logger.info(f"💾 Saved {sender} message: {message.id}")
            return message
        except Conversation.DoesNotExist:
            logger.error(f"❌ Conversation {self.conversation_id} not found!")
            raise
        except Exception as e:
            logger.error(f"❌ Failed to save message: {e}")
            raise
    
    @database_sync_to_async
    def get_conversation_history(self):
        """✅ GET CONVERSATION HISTORY FROM DATABASE."""
        try:
            messages = Message.objects.filter(
                conversation_id=self.conversation_id
            ).order_by('created_at').values('sender', 'content', 'created_at')
            
            message_list = list(messages)
            logger.info(f"📚 Retrieved {len(message_list)} messages from DB")
            
            return [{
                'sender': msg['sender'],
                'content': msg['content'],
                'timestamp': msg['created_at'].isoformat()
            } for msg in message_list]
        except Exception as e:
            logger.error(f"❌ Failed to get conversation history: {e}")
