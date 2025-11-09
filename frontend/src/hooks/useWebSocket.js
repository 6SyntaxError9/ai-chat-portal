/**
 * Custom React hook for WebSocket with better state management.
 */

import { useEffect, useState, useCallback, useRef } from 'react';
import { WebSocketService } from '../services/websocket';

export const useWebSocket = (conversationId, onMessageReceived) => {
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState(null);
  const wsRef = useRef(null);

  useEffect(() => {
    if (!conversationId) {
      console.warn('⚠️ No conversation ID provided to useWebSocket');
      return;
    }

    console.log('🔧 Setting up WebSocket for conversation:', conversationId);

    const handleMessage = (data) => {
      console.log('📨 Message handler called:', data.type);
      
      if (data.type === 'connection_established') {
        console.log('✅ Connection confirmed by server');
        setIsConnected(true);
        setError(null);
      } else if (data.type === 'message' && onMessageReceived) {
        onMessageReceived(data.message);
      } else if (data.type === 'error') {
        console.error('❌ Server error:', data.error);
        setError(data.error);
      }
    };

    const handleError = (error) => {
      console.error('❌ WebSocket error in hook:', error);
      setIsConnected(false);
      setError('Connection failed. Please check if backend is running.');
    };

    const handleClose = (event) => {
      console.log('🔌 WebSocket closed in hook');
      setIsConnected(false);
      
      if (event.code !== 1000) {
        setError('Connection lost. Attempting to reconnect...');
      }
    };

    // Create and connect WebSocket
    wsRef.current = new WebSocketService(
      conversationId,
      handleMessage,
      handleError,
      handleClose
    );

    wsRef.current.connect();

    // Cleanup on unmount
    return () => {
      console.log('🧹 Cleaning up WebSocket');
      if (wsRef.current) {
        wsRef.current.disconnect();
      }
    };
  }, [conversationId]); // Only recreate if conversationId changes

  const sendMessage = useCallback((message) => {
    if (!wsRef.current) {
      console.error('❌ WebSocket ref not available');
      return false;
    }

    const success = wsRef.current.sendMessage(message);
    if (!success) {
      setError('Failed to send message. Please check connection.');
    }
    return success;
  }, []);

  const sendTyping = useCallback((isTyping) => {
    if (wsRef.current) {
      wsRef.current.sendTyping(isTyping);
    }
  }, []);

  return {
    sendMessage,
    sendTyping,
    isConnected,
    error,
  };
};
