/**
 * Conversation card component for dashboard.
 */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { FiClock, FiMessageSquare, FiTrash2 } from 'react-icons/fi';
import { formatDistanceToNow } from 'date-fns';

export default function ConversationCard({ conversation, onDelete }) {
  const navigate = useNavigate();
  const isActive = conversation.status === 'active';

  const handleClick = () => {
    navigate(`/chat/${conversation.id}`);
  };

  const handleDelete = (e) => {
    e.stopPropagation();
    if (onDelete) {
      onDelete(conversation.id);
    }
  };

  return (
    <div
      onClick={handleClick}
      className="bg-slate-800 border border-slate-700 rounded-lg p-4 cursor-pointer hover:border-slate-600 hover:shadow-lg transition-all group animate-fade-in"
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <h3 className="text-lg font-bold text-white group-hover:text-blue-400 transition-colors flex-1 truncate pr-2">
          {conversation.title}
        </h3>
        <span
          className={`px-3 py-1 rounded-full text-xs font-semibold whitespace-nowrap ${
            isActive
              ? 'bg-green-600/20 border border-green-500/30 text-green-300'
              : 'bg-slate-600/20 border border-slate-500/30 text-slate-300'
          }`}
        >
          {isActive ? '● Active' : 'Ended'}
        </span>
      </div>

      {/* Last Message Preview */}
      {conversation.last_message && (
        <p className="text-sm text-slate-400 mb-3 line-clamp-2">
          {conversation.last_message.content}
        </p>
      )}

      {/* Footer */}
      <div className="flex items-center justify-between text-xs text-slate-500">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1">
            <FiClock size={14} />
            <span>
              {formatDistanceToNow(new Date(conversation.created_at), {
                addSuffix: true,
              })}
            </span>
          </div>

          <div className="flex items-center gap-1">
            <FiMessageSquare size={14} />
            <span>{conversation.message_count || 0}</span>
          </div>
        </div>

        <button
          onClick={handleDelete}
          className="p-1 hover:bg-red-600/20 rounded transition-colors text-slate-400 hover:text-red-400"
          title="Delete conversation"
        >
          <FiTrash2 size={16} />
        </button>
      </div>
    </div>
  );
}
