/**
 * Conversation intelligence page with semantic search.
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { conversationAPI } from '../services/api';
import { FiSearch, FiLoader, FiMessageSquare } from 'react-icons/fi';

export default function IntelligencePage() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const navigate = useNavigate();

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setSearched(true);

    try {
      const response = await conversationAPI.queryIntelligence({
        query: query.trim(),
        limit: 5,
      });
      setResults(response.data.results || []);
    } catch (error) {
      console.error('Search failed:', error);
      alert('Search failed. Please try again.');
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleViewConversation = (conversationId) => {
    navigate(`/chat/${conversationId}`);
  };

  return (
    <div className="flex-1 bg-gradient-to-b from-slate-900 to-slate-800 overflow-y-auto">
      {/* Header */}
      <header className="bg-slate-950 border-b border-slate-700 px-6 py-6 sticky top-0 shadow-lg z-10">
        <h1 className="text-3xl font-bold text-white mb-2">
          Conversation Intelligence
        </h1>
        <p className="text-slate-400">
          Ask questions about your past conversations using natural language
        </p>
      </header>

      {/* Search Section */}
      <div className="p-6">
        <form onSubmit={handleSearch} className="mb-8">
          <div className="flex gap-3">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="E.g., 'What did I discuss about travel?' or 'Find conversations about AI'"
              className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20"
            />
            <button
              type="submit"
              disabled={loading || !query.trim()}
              className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 disabled:cursor-not-allowed rounded-lg font-semibold flex items-center gap-2 transition-colors min-w-[120px] justify-center"
            >
              {loading ? (
                <>
                  <FiLoader className="animate-spin" size={20} />
                  Searching
                </>
              ) : (
                <>
                  <FiSearch size={20} />
                  Search
                </>
              )}
            </button>
          </div>
        </form>

        {/* Results Section */}
        {!searched ? (
          <div className="flex flex-col items-center justify-center h-64">
            <div className="text-center max-w-md">
              <div className="text-6xl mb-4">🧠</div>
              <h3 className="text-xl font-semibold text-slate-300 mb-2">
                Intelligent Search
              </h3>
              <p className="text-slate-400">
                Search across your conversations using natural language. Our AI
                understands context and meaning, not just keywords.
              </p>
              <div className="mt-6 space-y-2 text-left">
                <p className="text-sm text-slate-500">
                  <strong>Try asking:</strong>
                </p>
                <ul className="text-sm text-slate-400 space-y-1">
                  <li>• "What did I discuss about travel plans?"</li>
                  <li>• "Find conversations about machine learning"</li>
                  <li>• "When did I talk about the project deadline?"</li>
                </ul>
              </div>
            </div>
          </div>
        ) : loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
              <p className="text-slate-400">Analyzing conversations...</p>
            </div>
          </div>
        ) : results.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64">
            <div className="text-center">
              <div className="text-6xl mb-4">🔍</div>
              <h3 className="text-xl font-semibold text-slate-300 mb-2">
                No results found
              </h3>
              <p className="text-slate-400">
                Try rephrasing your question or use different keywords
              </p>
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-white">
                Found {results.length} relevant conversation{results.length !== 1 ? 's' : ''}
              </h2>
            </div>

            {results.map((result, index) => (
              <div
                key={index}
                className="bg-slate-800 border border-slate-700 rounded-lg p-6 hover:border-slate-600 transition-all cursor-pointer animate-fade-in"
                onClick={() => handleViewConversation(result.conversation_id)}
              >
                {/* Similarity Score */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <h3 className="text-xl font-bold text-white mb-1">
                      {result.conversation.title}
                    </h3>
                    <div className="flex items-center gap-4 text-sm text-slate-400">
                      <span>
                        {new Date(result.conversation.created_at).toLocaleDateString()}
                      </span>
                      <span>
                        {result.conversation.message_count || 0} messages
                      </span>
                    </div>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <div className="px-3 py-1 bg-blue-600/20 border border-blue-500/30 rounded-full">
                      <span className="text-blue-300 font-semibold text-sm">
                        {(result.similarity_score * 100).toFixed(0)}% match
                      </span>
                    </div>
                  </div>
                </div>

                {/* Summary */}
                {result.conversation.summary && (
                  <p className="text-slate-300 mb-4 leading-relaxed">
                    {result.conversation.summary}
                  </p>
                )}

                {/* Key Topics */}
                {result.conversation.key_topics &&
                  result.conversation.key_topics.length > 0 && (
                    <div className="mb-4">
                      <h4 className="text-sm font-semibold text-slate-400 mb-2">
                        Key Topics:
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {result.conversation.key_topics.map((topic, i) => (
                          <span
                            key={i}
                            className="bg-blue-600/20 border border-blue-500/30 text-blue-300 px-3 py-1 rounded-full text-sm"
                          >
                            {topic}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                {/* View Button */}
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleViewConversation(result.conversation_id);
                  }}
                  className="flex items-center gap-2 text-blue-400 hover:text-blue-300 transition-colors"
                >
                  <FiMessageSquare size={16} />
                  <span className="text-sm font-semibold">View Conversation</span>
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
