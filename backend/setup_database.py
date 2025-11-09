"""
Database setup and validation script.
Run with: python setup_database.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_chat_portal.settings')
django.setup()

from django.contrib.auth.models import User
from django.db import connection
from django.core.management import call_command
from chat.models import Conversation, Message, ConversationMetadata


def test_database_connection():
    """Test if database is accessible."""
    print("\n🔍 Testing database connection...")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        print("✅ Database connection successful!")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


def run_migrations():
    """Apply all pending migrations."""
    print("\n🔄 Running migrations...")
    try:
        call_command('migrate', '--noinput')
        print("✅ Migrations applied successfully!")
        return True
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False


def create_test_user():
    """Create a test user for development."""
    print("\n👤 Creating test user...")
    try:
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@example.com',
                'first_name': 'Test',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
            }
        )
        
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"✅ Created user: {user.username}")
        else:
            print(f"ℹ️  User already exists: {user.username}")
        
        return user
    except Exception as e:
        print(f"❌ Failed to create user: {e}")
        return None


def create_sample_conversation(user):
    """Create a sample conversation with messages."""
    print("\n💬 Creating sample conversation...")
    try:
        # Create conversation
        conversation, created = Conversation.objects.get_or_create(
            title='Sample Conversation',
            user=user,
            defaults={
                'description': 'A sample conversation for testing',
                'status': 'active'
            }
        )
        
        if created:
            print(f"✅ Created conversation: {conversation.title}")
            
            # Create metadata
            ConversationMetadata.objects.get_or_create(
                conversation=conversation,
                defaults={'analysis_depth': 'basic'}
            )
            
            # Create sample messages
            messages = [
                {'sender': 'user', 'content': 'Hello! Can you help me understand AI?'},
                {'sender': 'ai', 'content': 'Of course! AI stands for Artificial Intelligence. It refers to computer systems that can perform tasks that typically require human intelligence.'},
                {'sender': 'user', 'content': 'What are some real-world applications?'},
                {'sender': 'ai', 'content': 'AI is used in many areas: virtual assistants (Siri, Alexa), recommendation systems (Netflix, Amazon), autonomous vehicles, medical diagnosis, and natural language processing like our conversation!'},
            ]
            
            for msg_data in messages:
                Message.objects.create(
                    conversation=conversation,
                    sender=msg_data['sender'],
                    content=msg_data['content']
                )
            
            print(f"✅ Created {len(messages)} sample messages")
        else:
            print(f"ℹ️  Conversation already exists: {conversation.title}")
        
        return conversation
    except Exception as e:
        print(f"❌ Failed to create conversation: {e}")
        return None


def verify_setup():
    """Verify everything is working."""
    print("\n🔍 Verifying setup...")
    try:
        user_count = User.objects.count()
        conv_count = Conversation.objects.count()
        msg_count = Message.objects.count()
        
        print(f"📊 Database Statistics:")
        print(f"   Users: {user_count}")
        print(f"   Conversations: {conv_count}")
        print(f"   Messages: {msg_count}")
        
        if user_count > 0 and conv_count > 0 and msg_count > 0:
            print("✅ Database setup verified successfully!")
            return True
        else:
            print("⚠️  Database is empty - might need to run setup again")
            return False
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False


def main():
    """Main setup function."""
    print("=" * 60)
    print("🚀 AI Chat Portal - Database Setup")
    print("=" * 60)
    
    # Test connection
    if not test_database_connection():
        print("\n❌ Cannot proceed without database connection!")
        print("💡 Make sure PostgreSQL is running:")
        print("   Docker: docker run --name ai-chat-postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres:15-alpine")
        print("   Or check your local PostgreSQL service")
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        print("\n❌ Cannot proceed without migrations!")
        sys.exit(1)
    
    # Create test user
    user = create_test_user()
    if not user:
        print("\n❌ Cannot proceed without test user!")
        sys.exit(1)
    
    # Create sample data
    conversation = create_sample_conversation(user)
    
    # Verify everything
    verify_setup()
    
    print("\n" + "=" * 60)
    print("✅ Database setup complete!")
    print("=" * 60)
    print("\n📝 Test Credentials:")
    print("   Username: testuser")
    print("   Password: testpass123")
    print("\n🚀 Next steps:")
    print("   1. Start backend: daphne -b 0.0.0.0 -p 8000 ai_chat_portal.asgi:application")
    print("   2. Start frontend: cd frontend && npm run dev")
    print("   3. Login at: http://localhost:5173")
    print("\n")


if __name__ == '__main__':
    main()
