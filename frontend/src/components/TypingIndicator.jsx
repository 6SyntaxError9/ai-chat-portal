/**
 * Typing indicator component for AI responses.
 */

import React from 'react';

export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-2 animate-fade-in">
      <div className="flex items-center gap-1 px-4 py-3 bg-slate-700 rounded-lg rounded-bl-none">
        <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" />
        <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
        <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
      </div>
      <span className="text-xs text-slate-500">AI is typing...</span>
    </div>
  );
}
