# AI Chat Portal 🤖💬

A full-stack AI-powered chat application with intelligent conversation management, semantic search, and real-time messaging.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Django](https://img.shields.io/badge/Django-5.1-green)
![React](https://img.shields.io/badge/React-18-61dafb)
![LM Studio](https://img.shields.io/badge/LM%20Studio-Compatible-purple)

## ✨ Features

### 1. **Real-Time Chat**
- Seamless conversation with local LLM (via LM Studio)
- WebSocket-based real-time messaging
- Message history and persistence
- Voice input support (Chrome)

### 2. **Conversation Storage**
- SQLite database for development
- Complete message history with timestamps
- Conversation metadata and analytics
- User-friendly conversation management

### 3. **AI-Powered Summarization**
- Automatic conversation summarization when ended
- Topic extraction using AI
- Sentiment analysis
- Key insights generation

### 4. **Intelligent Search**
- Semantic search across past conversations
- Hybrid keyword + AI search
- Relevance scoring
- Search in titles, summaries, topics, and messages

## 🏗️ Architecture

ai-chat-portal/
├── backend/ # Django backend
│ ├── ai_chat_portal/ # Project settings
│ ├── chat/ # Chat models & WebSocket consumers
│ ├── api/ # REST API endpoints
│ ├── ai_module/ # LLM integration & analysis
│ ├── manage.py
│ └── requirements.txt
│
└── frontend/ # React frontend
├── src/
│ ├── components/ # Reusable components
│ ├── pages/ # Main pages
│ ├── services/ # API services
│ └── hooks/ # Custom hooks
├── package.json
└── vite.config.js

text

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- [LM Studio](https://lmstudio.ai/) (for AI features)
- Git

### 1. Clone Repository

git clone https://github.com/YOUR_USERNAME/ai-chat-portal.git
cd ai-chat-portal

text

### 2. Backend Setup

Navigate to backend
cd backend

Create virtual environment
python -m venv venv

Activate virtual environment
Windows:
venv\Scripts\activate

Linux/Mac:
source venv/bin/activate

Install dependencies
pip install -r requirements.txt

Run migrations
python manage.py migrate

Create test data (optional)
python manage.py shell < create_test_data.py

Start backend server
daphne -b 0.0.0.0 -p 8000 ai_chat_portal.asgi:application

text

**Backend will run on:** http://localhost:8000

### 3. Frontend Setup

Open new terminal
cd frontend

Install dependencies
npm install

Start development server
npm run dev

text

**Frontend will run on:** http://localhost:5173

### 4. LM Studio Setup (Optional for AI features)

1. Download and install [LM Studio](https://lmstudio.ai/)
2. Download a model (recommended: `qwen2.5-coder-7b-instruct`)
3. Go to "Local Server" tab
4. Click "Start Server"
5. Server should run on port 1234

> **Note**: AI features (summarization, intelligent search) will use fallback methods if LM Studio is not running.

## 📖 Usage Guide

### Starting a Conversation

1. Open http://localhost:5173
2. Click **"New Chat"** button
3. Type your message and press Enter
4. AI will respond in real-time

### Ending a Conversation

1. In an active chat, click **"End Chat"** button
2. AI will generate:
   - Summary of the conversation
   - Key topics discussed
   - Sentiment analysis
3. View analysis results page

### Intelligent Search

1. Go to **"Intelligence"** page
2. Enter natural language query (e.g., "travel planning")
3. System searches across all conversations
4. Click result to open conversation

### Analytics

1. Click **"Analytics"** on any conversation
2. View:
   - Message statistics
   - Duration and timestamps
   - Sentiment trends
   - Key topics

## 🛠️ Configuration

### Backend Configuration

**File: `backend/ai_chat_portal/settings.py`**

Database (default: SQLite)
DATABASES = {
'default': {
'ENGINE': 'django.db.backends.sqlite3',
'NAME': BASE_DIR / 'db.sqlite3',
}
}

LM Studio URL
LM_STUDIO_BASE_URL = "http://localhost:1234"

text

### Frontend Configuration

**File: `frontend/.env`**

VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_BASE_URL=ws://localhost:8000

text

## 🧪 Testing

### Backend Tests

cd backend
python manage.py test

text

### Test Intelligence Search

python test_intelligence.py

text

### Test LM Studio Connection

python test_lmstudio.py

text

## 📦 Project Structure

### Backend Components

- **`chat/models.py`**: Database models (Conversation, Message, Metadata)
- **`chat/consumers.py`**: WebSocket handlers for real-time chat
- **`api/views.py`**: REST API endpoints
- **`ai_module/llm_client.py`**: LM Studio integration
- **`ai_module/conversation_analyzer.py`**: AI analysis functions

### Frontend Components

- **`pages/DashboardPage.jsx`**: Main conversation list
- **`pages/ChatPage.jsx`**: Chat interface
- **`pages/IntelligencePage.jsx`**: Semantic search
- **`pages/AnalysisResultPage.jsx`**: Analysis display
- **`components/ChatInterface.jsx`**: Message display & input
- **`services/api.js`**: API client

## 🔧 Troubleshooting

### Backend won't start

Check if port 8000 is in use
netstat -ano | findstr :8000

Use different port
daphne -b 0.0.0.0 -p 8001 ai_chat_portal.asgi:application

text

### Frontend won't start

Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

text

### WebSocket connection fails

1. Ensure backend is running with `daphne` (not `runserver`)
2. Check browser console for WebSocket URL
3. Verify CORS settings in `settings.py`

### LM Studio not connecting

1. Verify LM Studio server is running
2. Check port is 1234
3. Test manually: `curl http://localhost:1234/v1/models`

### Intelligence search returns no results

1. Ensure conversations have been ended (generates summaries)
2. Check database has conversations: `python manage.py shell`
3. Try simple keyword like "hi" or "help"

## 📊 Database Schema

### Conversation Table

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| title | String | Conversation title |
| description | Text | Optional description |
| summary | Text | AI-generated summary |
| key_topics | JSON | Extracted topics |
| sentiment_score | Float | -1 to 1 |
| status | String | active/ended |
| user_id | FK | User reference |

### Message Table

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| conversation_id | FK | Conversation reference |
| sender | String | user/ai |
| content | Text | Message content |
| created_at | DateTime | Timestamp |
| is_bookmarked | Boolean | Bookmark flag |

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## 📝 Development Roadmap

- [ ] Multi-user authentication
- [ ] PostgreSQL for production
- [ ] Vector embeddings for better search
- [ ] Export conversations
- [ ] Dark/light theme toggle
- [ ] Mobile app (React Native)

## 🐛 Known Issues

- Voice input only works in Chrome
- Large conversations (1000+ messages) may slow down
- LM Studio required for best AI features

## 📄 License

MIT License - See LICENSE file for details

## 👤 Author

**Kshitiz Sharma**
- GitHub: [@6SyntaxError9](https://github.com/6SyntaxError9)
- LinkedIn: [Kshitiz Sharma](https://www.linkedin.com/in/kshitiz-sharma-4623b620a/)

## 🙏 Acknowledgments

- [LM Studio](https://lmstudio.ai/) for local LLM support
- [Django Channels](https://channels.readthedocs.io/) for WebSocket
- [React](https://react.dev/) for frontend framework
- [Tailwind CSS](https://tailwindcss.com/) for styling

## 📞 Support

For issues and questions:
- Open an issue on GitHub


---

**⭐ Star this repo if you find it useful!**
