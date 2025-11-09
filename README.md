# 🚀 AI Chat Portal

A modern, full-stack AI chat application with real-time WebSocket messaging, conversation intelligence, and semantic search powered by local LLM via LM Studio.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-5.0-green)
![React](https://img.shields.io/badge/React-18-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![WebSocket](https://img.shields.io/badge/WebSocket-Channels-orange)

## ✨ Features

- 🔄 **Real-time Chat** - WebSocket-powered instant messaging
- 🤖 **Local AI** - Powered by LM Studio (privacy-first, no API costs)
- 💬 **Conversation Management** - Create, view, and archive conversations
- 📊 **Analytics** - AI-generated summaries and sentiment analysis
- 🧠 **Semantic Search** - Find conversations by meaning using embeddings
- 🎯 **Sentiment Tracking** - Monitor conversation mood over time
- 🔖 **Message Features** - Bookmark messages and add reactions
- 🎤 **Voice Input** - Speech-to-text support (Chrome)
- 📱 **Responsive Design** - Works on all devices
- 🌙 **Dark Mode** - Beautiful dark theme

## 🛠️ Tech Stack

**Backend:**
- Django 5.0 + Django REST Framework
- Django Channels (WebSocket)
- PostgreSQL 15
- LM Studio (local LLM inference)

**Frontend:**
- React 18 + Vite
- Tailwind CSS
- Zustand (state management)
- Axios (HTTP client)

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or use Docker)
- LM Studio (for AI features)
- Git

## 🚀 Quick Start

### 1. Clone Repository

git clone https://github.com/yourusername/ai-chat-portal.git
cd ai-chat-portal

text

### 2. Backend Setup

cd backend

Create virtual environment
python -m venv venv

Activate (Windows)
venv\Scripts\activate

Or Mac/Linux:
source venv/bin/activate
Install dependencies
pip install -r requirements.txt

Copy environment file
cp .env.example .env

Edit .env with your database settings
Run migrations
python manage.py makemigrations
python manage.py migrate

Create default user
python manage.py shell

In shell: from django.contrib.auth.models import User; User.objects.get_or_create(username='default_user')
Exit: exit()
Start server with Daphne (for WebSocket support)
daphne -b 0.0.0.0 -p 8000 ai_chat_portal.asgi:application

text

### 3. Frontend Setup

cd frontend

Install dependencies
npm install

Copy environment file
cp .env.example .env

Start development server
npm run dev

text

### 4. LM Studio Setup (Optional for AI features)

1. Download from https://lmstudio.ai/
2. Install and launch
3. Download a model (recommended: qwen2.5-coder-7b-instruct)
4. Go to Developer tab → Start Server (port 1234)

### 5. Access Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/api
- **Admin Panel**: http://localhost:8000/admin

## 📁 Project Structure

ai-chat-portal/
├── backend/ # Django backend
│ ├── ai_chat_portal/ # Project settings
│ ├── chat/ # Chat app (models, views)
│ ├── api/ # REST API endpoints
│ ├── ai_module/ # AI/LLM integration
│ └── manage.py
├── frontend/ # React frontend
│ ├── src/
│ │ ├── components/ # React components
│ │ ├── pages/ # Page components
│ │ ├── services/ # API services
│ │ └── hooks/ # Custom hooks
│ └── package.json
└── README.md

text

## 🔧 Configuration

### Backend (.env)
DB_NAME=ai_chat_portal
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
LM_STUDIO_BASE_URL=http://localhost:1234

text

### Frontend (.env)
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_BASE_URL=ws://localhost:8000

text

## 🐳 Docker Deployment

Start all services
docker-compose up -d

View logs
docker-compose logs -f

Stop services
docker-compose down

text

## 📖 API Documentation

### Key Endpoints

- `GET /api/conversations/` - List conversations
- `POST /api/conversations/` - Create conversation
- `GET /api/conversations/{id}/` - Get details
- `POST /api/conversations/{id}/end_conversation/` - End & analyze
- `POST /api/conversations/query_intelligence/` - Semantic search
- `GET /api/messages/?conversation_id={id}` - Get messages

### WebSocket
ws://localhost:8000/ws/chat/{conversation_id}/

text

## 🧪 Testing

### Backend
cd backend
python manage.py test

text

### Frontend
cd frontend
npm run test

text

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 🙏 Acknowledgments

- Django team for the framework
- React team for the UI library
- LM Studio for local LLM inference
- Tailwind CSS for styling

## 📞 Support

- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/ai-chat-portal/issues)
- 📧 Email: your.email@example.com

---

**Built with ❤️ using Django, React, and LM Studio**
File 3: backend/.env.example
text
# Django Settings
DEBUG=True
SECRET_KEY=change-this-in-production-use-strong-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DB_ENGINE=django.db.backends.postgresql
DB_NAME=ai_chat_portal
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# LM Studio Configuration
LM_STUDIO_BASE_URL=http://localhost:1234
LM_STUDIO_MODEL=qwen2.5-coder-7b-instruct
LM_STUDIO_EMBEDDINGS_MODEL=nomic-ai/nomic-embed-text-v1.5-GGUF

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
File 4: frontend/.env.example
text
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_BASE_URL=ws://localhost:8000
File 5: LICENSE (Root directory)
text
MIT License

Copyright (c) 2025 AI Chat Portal

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.