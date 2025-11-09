/**
 * Dashboard page showing all conversations.
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { conversationAPI } from '../services/api';
import ConversationCard from '../components/ConversationCard';
import { FiPlus, FiSearch, FiFilter } from 'react-icons/fi';

export default function DashboardPage() {
  const [conversations, setConversations] = useState([]);
  const [filteredConversations, setFilteredConversations] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [filter, setFilter] = useState('all'); // all, active, ended
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false); // ADD THIS
  const navigate = useNavigate();

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    filterConversations();
  }, [conversations, searchQuery, filter]);

  const loadConversations = async () => {
    try {
      const response = await conversationAPI.list();
      setConversations(response.data);
    } catch (error) {
      console.error('Failed to load conversations:', error);
      alert('Failed to load conversations');
    } finally {
      setLoading(false);
    }
  };

  const filterConversations = () => {
    let filtered = conversations;

    // Filter by status
    if (filter !== 'all') {
      filtered = filtered.filter((c) => c.status === filter);
    }

    // Filter by search query
    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(
        (c) =>
          c.title.toLowerCase().includes(query) ||
          c.last_message?.content?.toLowerCase().includes(query)
      );
    }

    setFilteredConversations(filtered);
  };

    const handleCreateNew = async () => {
      try {
        setCreating(true);
        
        // Create conversation in database
        const title = `Conversation ${new Date().toLocaleString()}`;
        console.log('🔨 Creating new conversation:', title);
        
        const response = await conversationAPI.create({
          title: title,
          description: 'New conversation'
        });
        
        console.log('✅ Conversation created:', response.data);
        
        // Navigate to chat with the real ID from database
        navigate(`/chat/${response.data.id}`);
      } catch (error) {
        console.error('❌ Failed to create conversation:', error);
        alert('Failed to create conversation. Make sure backend is running!');
      } finally {
        setCreating(false);
      }
    };


  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this conversation?')) {
      return;
    }

    try {
      await conversationAPI.delete(id);
      setConversations((prev) => prev.filter((c) => c.id !== id));
    } catch (error) {
      console.error('Failed to delete conversation:', error);
      alert('Failed to delete conversation');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gradient-to-b from-slate-900 to-slate-800">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-400">Loading conversations...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 bg-gradient-to-b from-slate-900 to-slate-800 overflow-y-auto">
      {/* Header */}
      <header className="bg-slate-950 border-b border-slate-700 px-6 py-6 sticky top-0 shadow-lg z-10">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-3xl font-bold text-white">Your Conversations</h1>
          <button
           onClick={handleCreateNew}
            disabled={creating}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 disabled:cursor-not-allowed px-4 py-2 rounded-lg font-semibold transition-colors"
          >
            {creating ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                Creating...
              </>
            ) : (
              <>
                <FiPlus size={20} />
                New Chat
              </>
            )}
          </button>
        </div>

        {/* Search and Filter */}
        <div className="flex gap-4">
          <div className="flex-1 relative">
            <FiSearch className="absolute left-3 top-3 text-slate-400" size={20} />
            <input
              type="text"
              placeholder="Search conversations..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-10 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
            />
          </div>

          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-blue-500"
          >
            <option value="all">All Status</option>
            <option value="active">Active</option>
            <option value="ended">Ended</option>
          </select>
        </div>
      </header>

      {/* Content */}
      <div className="p-6">
        {filteredConversations.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64">
            <div className="text-center">
              <div className="text-6xl mb-4">📭</div>
              <h3 className="text-xl font-semibold text-slate-300 mb-2">
                {searchQuery || filter !== 'all'
                  ? 'No conversations found'
                  : 'No conversations yet'}
              </h3>
              <p className="text-slate-400 mb-4">
                {searchQuery || filter !== 'all'
                  ? 'Try adjusting your search or filter'
                  : 'Create a new chat to start'}
              </p>
              {!searchQuery && filter === 'all' && (
                <button
                  onClick={handleCreateNew}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold transition-colors"
                >
                  Start New Chat
                </button>
              )}
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredConversations.map((conversation) => (
              <ConversationCard
                key={conversation.id}
                conversation={conversation}
                onDelete={handleDelete}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
