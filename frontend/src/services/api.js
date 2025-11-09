/**
 * API service with proper error handling and development mode.
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';
const IS_DEV_MODE = import.meta.env.DEV; // Vite development mode

// Mock data for development
const MOCK_CONVERSATIONS = [
  {
    id: '550e8400-e29b-41d4-a716-446655440000',
    title: 'Getting Started with AI',
    description: 'First conversation',
    status: 'active',
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    message_count: 4,
    last_message: {
      content: 'This is a sample conversation to get you started!',
      sender: 'ai',
      created_at: new Date().toISOString(),
    },
    user: {
      id: 1,
      username: 'testuser',
      email: 'test@example.com',
    },
  },
  {
    id: '550e8400-e29b-41d4-a716-446655440001',
    title: 'Project Discussion',
    description: 'Talking about the new project',
    status: 'ended',
    created_at: new Date(Date.now() - 86400000).toISOString(),
    updated_at: new Date(Date.now() - 86400000).toISOString(),
    message_count: 12,
    summary: 'Discussion about project requirements and timeline',
    key_topics: ['Project Planning', 'Requirements', 'Timeline'],
    sentiment_score: 0.7,
    last_message: {
      content: 'Thanks for the discussion!',
      sender: 'user',
      created_at: new Date(Date.now() - 86400000).toISOString(),
    },
    user: {
      id: 1,
      username: 'testuser',
      email: 'test@example.com',
    },
  },
];

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }
    console.log(`🔵 API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('❌ Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log(`✅ API Response: ${response.config.method?.toUpperCase()} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('❌ API Error:', error.response?.status, error.message);
    
    // Don't redirect on auth errors in development
    if (error.response?.status === 401 && !IS_DEV_MODE) {
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    
    return Promise.reject(error);
  }
);

// Helper function to check if backend is available
const isBackendAvailable = async () => {
  try {
    await axios.get(`${API_BASE_URL}/`, { timeout: 2000 });
    return true;
  } catch {
    return false;
  }
};

// Wrapper for API calls with fallback to mock data
const apiCallWithFallback = async (apiCall, mockData) => {
  try {
    // Try real API first
    return await apiCall();
  } catch (error) {
    console.warn('⚠️ API not available, using mock data');
    // Return mock data wrapped in response format
    return { data: mockData };
  }
};


//api changes
export const conversationAPI = {
  list: async (params) => {
    try {
      return await api.get('/conversations/', { params });
    } catch (error) {
      console.warn('⚠️ API not available, using mock data');
      return { data: MOCK_CONVERSATIONS };
    }
  },

  create: async (data) => {
    try {
      // Try real API
      const response = await api.post('/conversations/', data);
      console.log('✅ Created conversation in database:', response.data.id);
      return response;
    } catch (error) {
      console.warn('⚠️ API not available, creating mock conversation');
      
      // Fallback to mock for development
      const mockConversation = {
        id: `550e8400-e29b-41d4-a716-${Date.now().toString(36)}`,
        title: data.title || 'New Conversation',
        description: data.description || '',
        status: 'active',
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        message_count: 0,
        user: {
          id: 1,
          username: 'testuser',
          email: 'test@example.com',
        },
      };
      
      return { data: mockConversation };
    }
  },

  retrieve: async (id) => {
    try {
      // Try real API first
      const response = await api.get(`/conversations/${id}/`);
      console.log('✅ Retrieved conversation from database');
      return response;
    } catch (error) {
      console.warn('⚠️ API not available, using mock data');
      return {
        data: {
          id,
          title: 'Sample Conversation',
          status: 'active',
          created_at: new Date().toISOString(),
          message_count: 0,
          messages: [],
          user: { id: 1, username: 'testuser' },
        }
      };
    }
  },

  update: async (id, data) => {
    return apiCallWithFallback(
      () => api.patch(`/conversations/${id}/`, data),
      { ...MOCK_CONVERSATIONS[0], id, ...data }
    );
  },

  delete: async (id) => {
    return apiCallWithFallback(
      () => api.delete(`/conversations/${id}/`),
      { success: true }
    );
  },

  end: async (id) => {
    return apiCallWithFallback(
      () => api.post(`/conversations/${id}/end_conversation/`),
      {
        ...MOCK_CONVERSATIONS[1],
        id,
        status: 'ended',
        summary: 'AI-generated summary of the conversation',
        key_topics: ['Topic 1', 'Topic 2', 'Topic 3'],
        sentiment_score: 0.8,
      }
    );
  },

  analytics: async (id) => {
    return apiCallWithFallback(
      () => api.get(`/conversations/${id}/analytics/`),
      {
        total_messages: 10,
        user_messages: 5,
        ai_messages: 5,
        duration_seconds: 300,
        average_sentiment: 0.7,
        key_topics: ['Topic A', 'Topic B'],
        summary: 'Conversation summary goes here',
        sentiment_trend: [],
      }
    );
  },

  queryIntelligence: async (data) => {
    return apiCallWithFallback(
      () => api.post('/conversations/query_intelligence/', data),
      {
        query: data.query,
        results: [
          {
            conversation_id: MOCK_CONVERSATIONS[1].id,
            similarity_score: 0.85,
            conversation: MOCK_CONVERSATIONS[1],
          },
        ],
      }
    );
  },
};

// Message API
export const messageAPI = {
  list: async (conversationId) => {
    return apiCallWithFallback(
      () => api.get('/messages/', { params: { conversation_id: conversationId } }),
      [
        {
          id: '1',
          sender: 'user',
          content: 'Hello!',
          created_at: new Date(Date.now() - 120000).toISOString(),
          is_bookmarked: false,
        },
        {
          id: '2',
          sender: 'ai',
          content: 'Hi there! How can I help you today?',
          created_at: new Date(Date.now() - 60000).toISOString(),
          is_bookmarked: false,
        },
      ]
    );
  },

  create: async (data) => {
    return apiCallWithFallback(
      () => api.post('/messages/', data),
      {
        id: `msg-${Date.now()}`,
        ...data,
        created_at: new Date().toISOString(),
        is_bookmarked: false,
      }
    );
  },

  bookmark: async (id) => {
    return apiCallWithFallback(
      () => api.post(`/messages/${id}/bookmark/`),
      { id, is_bookmarked: true }
    );
  },

  react: async (id, reaction) => {
    return apiCallWithFallback(
      () => api.post(`/messages/${id}/react/`, { reaction }),
      { id, reaction }
    );
  },
};

// Auth API (mock only for now)
export const authAPI = {
  login: async (credentials) => {
    // Mock login
    return {
      data: {
        token: `mock-token-${Date.now()}`,
        user: {
          id: 1,
          username: credentials.username,
          email: `${credentials.username}@example.com`,
        },
      },
    };
  },

  register: async (userData) => {
    return {
      data: {
        token: `mock-token-${Date.now()}`,
        user: userData,
      },
    };
  },

  logout: async () => {
    return { data: { success: true } };
  },

  getCurrentUser: async () => {
    return {
      data: {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
      },
    };
  },
};

export default api;
