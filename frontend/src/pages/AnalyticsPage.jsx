/**
 * Analytics page for conversation insights.
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { conversationAPI } from '../services/api';
import { FiArrowLeft, FiTrendingUp, FiMessageSquare, FiClock } from 'react-icons/fi';

export default function AnalyticsPage() {
  const { conversationId } = useParams();
  const navigate = useNavigate();
  const [analytics, setAnalytics] = useState(null);
  const [conversation, setConversation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, [conversationId]);

  const loadAnalytics = async () => {
    try {
      const [analyticsRes, conversationRes] = await Promise.all([
        conversationAPI.analytics(conversationId),
        conversationAPI.retrieve(conversationId),
      ]);
      
      setAnalytics(analyticsRes.data);
      setConversation(conversationRes.data);
    } catch (error) {
      console.error('Failed to load analytics:', error);
      alert('Failed to load analytics');
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const getSentimentColor = (score) => {
    if (score > 0.3) return 'text-green-400';
    if (score < -0.3) return 'text-red-400';
    return 'text-yellow-400';
  };

  const getSentimentLabel = (score) => {
    if (score > 0.3) return 'Positive';
    if (score < -0.3) return 'Negative';
    return 'Neutral';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gradient-to-b from-slate-900 to-slate-800">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-400">Loading analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 bg-gradient-to-b from-slate-900 to-slate-800 overflow-y-auto">
      {/* Header */}
      <header className="bg-slate-950 border-b border-slate-700 px-6 py-6 sticky top-0 shadow-lg z-10">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate(-1)}
            className="p-2 hover:bg-slate-800 rounded-lg transition-colors"
          >
            <FiArrowLeft size={20} />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-white">Conversation Analytics</h1>
            <p className="text-slate-400 mt-1">{conversation?.title}</p>
          </div>
        </div>
      </header>

      {/* Content */}
      <div className="p-6 max-w-6xl mx-auto">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <div className="flex items-center gap-3 mb-2">
              <FiMessageSquare className="text-blue-400" size={24} />
              <h3 className="text-slate-400 text-sm">Total Messages</h3>
            </div>
            <p className="text-3xl font-bold text-white">{analytics?.total_messages || 0}</p>
          </div>

          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <div className="flex items-center gap-3 mb-2">
              <FiTrendingUp className="text-green-400" size={24} />
              <h3 className="text-slate-400 text-sm">Average Sentiment</h3>
            </div>
            <p className={`text-3xl font-bold ${getSentimentColor(analytics?.average_sentiment || 0)}`}>
              {getSentimentLabel(analytics?.average_sentiment || 0)}
            </p>
          </div>

          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <div className="flex items-center gap-3 mb-2">
              <FiClock className="text-purple-400" size={24} />
              <h3 className="text-slate-400 text-sm">Duration</h3>
            </div>
            <p className="text-3xl font-bold text-white">
              {Math.floor((analytics?.duration_seconds || 0) / 60)}m
            </p>
          </div>

          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <div className="flex items-center gap-3 mb-2">
              <FiMessageSquare className="text-yellow-400" size={24} />
              <h3 className="text-slate-400 text-sm">User Messages</h3>
            </div>
            <p className="text-3xl font-bold text-white">{analytics?.user_messages || 0}</p>
          </div>
        </div>

        {/* Summary */}
        {analytics?.summary && (
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 mb-8">
            <h2 className="text-xl font-bold text-white mb-4">AI-Generated Summary</h2>
            <p className="text-slate-300 leading-relaxed">{analytics.summary}</p>
          </div>
        )}

        {/* Key Topics */}
        {analytics?.key_topics && analytics.key_topics.length > 0 && (
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 mb-8">
            <h2 className="text-xl font-bold text-white mb-4">Key Topics Discussed</h2>
            <div className="flex flex-wrap gap-3">
              {analytics.key_topics.map((topic, index) => (
                <span
                  key={index}
                  className="bg-blue-600/20 border border-blue-500/30 text-blue-300 px-4 py-2 rounded-lg text-sm font-semibold"
                >
                  {topic}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Sentiment Trend */}
        {analytics?.sentiment_trend && analytics.sentiment_trend.length > 0 && (
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <h2 className="text-xl font-bold text-white mb-4">Sentiment Over Time</h2>
            <div className="space-y-2">
              {analytics.sentiment_trend.slice(0, 10).map((item, index) => (
                <div key={index} className="flex items-center gap-4">
                  <span className="text-xs text-slate-500 w-16">
                    {item.sender === 'user' ? 'You' : 'AI'}
                  </span>
                  <div className="flex-1 bg-slate-900 rounded-full h-2 overflow-hidden">
                    <div
                      className={`h-full ${
                        item.score > 0.3
                          ? 'bg-green-500'
                          : item.score < -0.3
                          ? 'bg-red-500'
                          : 'bg-yellow-500'
                      }`}
                      style={{ width: `${((item.score + 1) / 2) * 100}%` }}
                    />
                  </div>
                  <span className="text-xs text-slate-400 w-12 text-right">
                    {item.score.toFixed(2)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
