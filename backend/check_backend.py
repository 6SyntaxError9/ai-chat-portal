"""
Backend diagnostic script.
Run this to find out what's broken.
"""

import os
import sys
import django

print("=" * 60)
print("🔍 AI Chat Portal - Backend Diagnostics")
print("=" * 60)

# 1. Check Python version
print(f"\n1. Python Version: {sys.version}")

# 2. Check if Django is installed
try:
    import django
    print(f"2. Django Version: {django.get_version()} ✅")
except ImportError:
    print("2. Django: NOT INSTALLED ❌")
    sys.exit(1)

# 3. Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_chat_portal.settings')
try:
    django.setup()
    print("3. Django Setup: SUCCESS ✅")
except Exception as e:
    print(f"3. Django Setup: FAILED ❌")
    print(f"   Error: {e}")
    sys.exit(1)

# 4. Check database connection
from django.db import connection
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    print("4. Database Connection: SUCCESS ✅")
except Exception as e:
    print(f"4. Database Connection: FAILED ❌")
    print(f"   Error: {e}")

# 5. Check migrations
from django.core.management import call_command
from io import StringIO
try:
    out = StringIO()
    call_command('showmigrations', '--plan', stdout=out)
    print("5. Migrations: SUCCESS ✅")
except Exception as e:
    print(f"5. Migrations: FAILED ❌")
    print(f"   Error: {e}")

# 6. Check if models work
try:
    from chat.models import Conversation, Message
    conv_count = Conversation.objects.count()
    msg_count = Message.objects.count()
    print(f"6. Models: SUCCESS ✅")
    print(f"   Conversations: {conv_count}")
    print(f"   Messages: {msg_count}")
except Exception as e:
    print(f"6. Models: FAILED ❌")
    print(f"   Error: {e}")

# 7. Check ASGI configuration
try:
    from ai_chat_portal.asgi import application
    print("7. ASGI Application: SUCCESS ✅")
except Exception as e:
    print(f"7. ASGI Application: FAILED ❌")
    print(f"   Error: {e}")

# 8. Check REST Framework
try:
    from rest_framework import serializers
    print("8. REST Framework: SUCCESS ✅")
except ImportError:
    print("8. REST Framework: NOT INSTALLED ❌")

# 9. Check Channels
try:
    import channels
    print(f"9. Channels: SUCCESS ✅ (v{channels.__version__})")
except ImportError:
    print("9. Channels: NOT INSTALLED ❌")

# 10. Check CORS headers
try:
    import corsheaders
    print(f"10. CORS Headers: SUCCESS ✅")
except ImportError:
    print("10. CORS Headers: NOT INSTALLED ❌")

# 11. Check if port 8000 is available
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = sock.connect_ex(('127.0.0.1', 8000))
if result == 0:
    print("11. Port 8000: OCCUPIED ⚠️ (something already running)")
else:
    print("11. Port 8000: AVAILABLE ✅")
sock.close()

# 12. Try importing all views
try:
    from api.views import ConversationViewSet, MessageViewSet
    print("12. API Views: SUCCESS ✅")
except Exception as e:
    print(f"12. API Views: FAILED ❌")
    print(f"   Error: {e}")

print("\n" + "=" * 60)
print("✅ Diagnostics Complete")
print("=" * 60)
