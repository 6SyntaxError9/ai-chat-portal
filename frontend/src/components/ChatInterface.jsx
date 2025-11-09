/**
 * Main chat interface component with real-time messaging.
 */

import React, { useEffect, useRef, useState, useCallback } from 'react';
import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';
import { useWebSocket } from '../hooks/useWebSocket';
import { messageAPI } from '../services/api';
import { FiSend, FiLoader, FiMic, FiAlertCircle } from 'react-icons/fi';

export default function ChatInterface({ conversationId }) {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Load existing messages
  useEffect(() => {
    loadMessages();
  }, [conversationId]);

  const loadMessages = async () => {
    try {
      const response = await messageAPI.list(conversationId);
      const formattedMessages = response.data.map(msg => ({
        id: msg.id,
        sender: msg.sender,
        content: msg.content,
        timestamp: msg.created_at,
        is_bookmarked: msg.is_bookmarked,
        reaction: msg.reaction,
      }));
      setMessages(formattedMessages);
    } catch (error) {
      console.error('Failed to load messages:', error);
      setError('Failed to load conversation history');
    }
  };

  const handleNewMessage = useCallback((newMessage) => {
    setMessages(prev => {
      // Check if message already exists (avoid duplicates)
      if (prev.some(m => m.id === newMessage.id)) {
        return prev;
      }
      return [...prev, newMessage];
    });
    setIsLoading(false);
  }, []);

  const { sendMessage, sendTyping, isConnected, error: wsError } = useWebSocket(

    conversationId,
    handleNewMessage
  );

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    const trimmedMessage = inputValue.trim();

    if (!trimmedMessage || isLoading || !isConnected) return;

    setInputValue('');
    setIsLoading(true);
    setError(null);

    try {
      const success = sendMessage(trimmedMessage);
      
      if (!success) {
        setError('Failed to send message. Please check your connection.');
        setIsLoading(false);
      }
    } catch (error) {
      console.error('Failed to send message:', error);
      setError('Failed to send message');
      setIsLoading(false);
    }
  };

  const handleInputChange = (e) => {
    setInputValue(e.target.value);
    
    // Send typing indicator
    if (e.target.value.length > 0) {
      sendTyping(true);
    } else {
      sendTyping(false);
    }
  };

  const handleVoiceInput = () => {
    if (!('webkitSpeechRecognition' in window)) {
      alert('Speech recognition not supported in this browser. Please use Chrome.');
      return;
    }

    const recognition = new window.webkitSpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setIsRecording(true);
    };

    recognition.onend = () => {
      setIsRecording(false);
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setInputValue(transcript);
      inputRef.current?.focus();
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      setIsRecording(false);
      setError('Voice input failed. Please try again.');
    };

    recognition.start();
  };

  const handleBookmark = async (messageId) => {
    try {
      await messageAPI.bookmark(messageId);
      setMessages(prev =>
        prev.map(msg =>
          msg.id === messageId
            ? { ...msg, is_bookmarked: !msg.is_bookmarked }
            : msg
        )
      );
    } catch (error) {
      console.error('Failed to bookmark message:', error);
    }
  };

  const handleReact = async (messageId) => {
    const reaction = prompt('Enter an emoji reaction:');
    if (!reaction) return;

    try {
      await messageAPI.react(messageId, reaction);
      setMessages(prev =>
        prev.map(msg =>
          msg.id === messageId ? { ...msg, reaction } : msg
        )
      );
    } catch (error) {
      console.error('Failed to add reaction:', error);
    }
  };

  return (
    <div className="flex flex-col h-full bg-slate-800">
      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto px-4 sm:px-6 py-8 space-y-4 scrollbar-thin">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="max-w-md">
              <div className="text-6xl mb-4">💬</div>
              <h2 className="text-2xl font-bold text-slate-100 mb-2">
                Start Your Conversation
              </h2>
              <p className="text-slate-400">
                Ask questions, discuss topics, or get help with anything you need
              </p>
            </div>
          </div>
        ) : (
          <>
            {messages.map((message) => (
              <MessageBubble
                key={message.id}
                message={message}
                onBookmark={handleBookmark}
                onReact={handleReact}
              />
            ))}
            {isLoading && <TypingIndicator />}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Error Message */}
      {error && (
        <div className="mx-6 mb-4 p-3 bg-red-900/50 border border-red-700 rounded-lg flex items-center gap-2 text-red-300">
          <FiAlertCircle size={20} />
          <span className="text-sm">{error}</span>
        </div>
      )}

      {/* Connection Status */}
      {!isConnected && (
        <div className="mx-6 mb-4 p-3 bg-yellow-900/50 border border-yellow-700 rounded-lg text-yellow-300 text-sm">
          ⚠️ Reconnecting to server...
        </div>
      )}

      {/* Input Area */}
      <form onSubmit={handleSendMessage} className="border-t border-slate-700 bg-slate-900 p-4 sm:p-6">
        <div className="flex gap-3">
          <input
            ref={inputRef}
            type="text"
            value={inputValue}
            onChange={handleInputChange}
            placeholder="Type your message..."
            className="flex-1 bg-slate-800 border border-slate-600 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all"
            disabled={isLoading || !isConnected}
          />

          <button
            type="button"
            onClick={handleVoiceInput}
            disabled={isRecording || !isConnected}
            className="p-3 bg-purple-600 hover:bg-purple-700 disabled:bg-slate-700 disabled:cursor-not-allowed rounded-lg text-white transition-colors"
            title="Voice input (Chrome only)"
          >
            {isRecording ? (
              <span className="animate-pulse">🎤</span>
            ) : (
              <FiMic size={20} />
            )}
          </button>

          <button
            type="submit"
            disabled={isLoading || !isConnected || !inputValue.trim()}
            className="p-3 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 disabled:cursor-not-allowed rounded-lg text-white transition-colors flex items-center justify-center min-w-[48px]"
          >
            {isLoading ? (
              <FiLoader className="animate-spin" size={20} />
            ) : (
              <FiSend size={20} />
            )}
          </button>
        </div>

        <p className="text-xs text-slate-500 mt-2">
          💡 Tip: End this conversation to generate analysis and summaries
        </p>
      </form>
    </div>
  );
}
