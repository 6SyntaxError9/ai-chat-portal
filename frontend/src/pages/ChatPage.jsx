/**
 * Chat page with conversation interface.
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import ChatInterface from '../components/ChatInterface';
import { conversationAPI } from '../services/api';
import { FiArrowLeft, FiDownload, FiBarChart } from 'react-icons/fi';

export default function ChatPage() {
  const { conversationId } = useParams();
  const navigate = useNavigate();
  const [conversation, setConversation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadConversation();
  }, [conversationId]);

  const loadConversation = async () => {
    try {
      console.log('🔍 Loading conversation:', conversationId);
      
      const response = await conversationAPI.retrieve(conversationId);
      
      console.log('✅ Conversation loaded:', response.data);
      console.log('   - ID:', response.data.id);
      console.log('   - Title:', response.data.title);
      console.log('   - Status:', response.data.status);
      console.log('   - Messages:', response.data.messages?.length || 0);
      
      setConversation(response.data);
    } catch (error) {
      console.error('❌ Failed to load conversation:', error);
      console.error('   - Conversation ID:', conversationId);
      console.error('   - Error details:', error.response?.data);
      
      alert(`Failed to load conversation: ${error.message}`);
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const handleEndConversation = async () => {
    if (!confirm('Are you sure you want to end this conversation? It will be analyzed and archived.')) {
      return;
    }

    try {
      await conversationAPI.end(conversationId);
      alert('Conversation ended and analyzed successfully!');
      navigate('/dashboard');
    } catch (error) {
      console.error('Failed to end conversation:', error);
      alert('Failed to end conversation. Please try again.');
    }
  };

  const handleViewAnalytics = () => {
    navigate(`/analytics/${conversationId}`);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gradient-to-b from-slate-900 to-slate-800">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-400">Loading conversation...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-b from-slate-900 to-slate-800">
      {/* Header */}
      <header className="bg-slate-950 border-b border-slate-700 px-6 py-4 shadow-lg">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/dashboard')}
              className="p-2 hover:bg-slate-800 rounded-lg transition-colors"
              title="Back to dashboard"
            >
              <FiArrowLeft size={20} />
            </button>
            <div>
              <h1 className="text-2xl font-bold text-white">
                {conversation?.title || 'Conversation'}
              </h1>
              <p className="text-sm text-slate-400">
                {conversation?.message_count || 0} messages
                {conversation?.status === 'active' ? ' • Active' : ' • Ended'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={handleViewAnalytics}
              className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg transition-colors"
            >
              <FiBarChart size={18} />
              <span>Analytics</span>
            </button>

            {conversation?.status === 'active' && (
              <button
                onClick={handleEndConversation}
                className="px-4 py-2 bg-red-600 hover:bg-red-700 rounded-lg font-semibold transition-colors"
              >
                End Chat
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Chat Interface */}
      <ChatInterface conversationId={conversationId} />
    </div>
  );
}
