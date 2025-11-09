/**
 * Message bubble component for displaying chat messages.
 */

import React from 'react';
import { formatDistanceToNow } from 'date-fns';
import { FiBookmark, FiSmile } from 'react-icons/fi';

export default function MessageBubble({ message, onBookmark, onReact }) {
  const isAI = message.sender === 'ai';
  
  const handleBookmark = (e) => {
    e.stopPropagation();
    if (onBookmark) onBookmark(message.id);
  };
  
  const handleReact = (e) => {
    e.stopPropagation();
    if (onReact) onReact(message.id);
  };

  return (
    <div className={`flex ${isAI ? 'justify-start' : 'justify-end'} animate-fade-in`}>
      <div className={`max-w-xs lg:max-w-md xl:max-w-2xl ${isAI ? 'mr-auto' : 'ml-auto'}`}>
        {/* Message Content */}
        <div
          className={`px-4 py-3 rounded-lg shadow-lg ${
            isAI
              ? 'bg-slate-700 text-slate-100 rounded-bl-none'
              : 'bg-gradient-to-br from-blue-600 to-blue-700 text-white rounded-br-none'
          }`}
        >
          <p className="break-words whitespace-pre-wrap leading-relaxed">
            {message.content}
          </p>
          
          {/* Reaction */}
          {message.reaction && (
            <div className="mt-2 text-xl">{message.reaction}</div>
          )}
        </div>

        {/* Message Footer */}
        <div className={`flex items-center gap-2 mt-1 px-2 ${isAI ? 'justify-start' : 'justify-end'}`}>
          <span className="text-xs text-slate-500">
            {message.timestamp
              ? formatDistanceToNow(new Date(message.timestamp), { addSuffix: true })
              : 'Just now'}
          </span>

          {/* Action Buttons */}
          <div className="flex items-center gap-1">
            {onBookmark && (
              <button
                onClick={handleBookmark}
                className={`p-1 rounded hover:bg-slate-800 transition-colors ${
                  message.is_bookmarked ? 'text-yellow-500' : 'text-slate-500'
                }`}
                title="Bookmark"
              >
                <FiBookmark size={14} />
              </button>
            )}
            
            {onReact && (
              <button
                onClick={handleReact}
                className="p-1 rounded hover:bg-slate-800 text-slate-500 transition-colors"
                title="React"
              >
                <FiSmile size={14} />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
