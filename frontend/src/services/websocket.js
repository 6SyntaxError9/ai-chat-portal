/**
 * WebSocket service for real-time chat.
 * Fixed version with better error handling and logging.
 */

const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000';

export class WebSocketService {
  constructor(conversationId, onMessage, onError, onClose) {
    this.conversationId = conversationId;
    this.onMessage = onMessage;
    this.onError = onError;
    this.onClose = onClose;
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectDelay = 1000;
    this.intentionalClose = false;
  }

  connect() {
    // Clean the conversation ID (remove any extra characters)
    const cleanId = String(this.conversationId).trim();
    const wsUrl = `${WS_BASE_URL}/ws/chat/${cleanId}/`;
    
    console.log('🔌 WebSocket Connection Details:');
    console.log('   Base URL:', WS_BASE_URL);
    console.log('   Conversation ID:', cleanId);
    console.log('   Full URL:', wsUrl);
    
    try {
      this.ws = new WebSocket(wsUrl);
      
      this.ws.onopen = () => {
        console.log('✅ WebSocket CONNECTED successfully!');
        console.log('   ReadyState:', this.ws.readyState);
        this.reconnectAttempts = 0;
        this.reconnectDelay = 1000;
      };
      
      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          console.log('📩 WebSocket message received:', data.type);
          
          if (this.onMessage) {
            this.onMessage(data);
          }
        } catch (error) {
          console.error('❌ Failed to parse WebSocket message:', error);
        }
      };
      
      this.ws.onerror = (error) => {
        console.error('❌ WebSocket ERROR:');
        console.error('   Error:', error);
        console.error('   ReadyState:', this.ws?.readyState);
        console.error('   URL:', wsUrl);
        
        if (this.onError) {
          this.onError(error);
        }
      };
      
      this.ws.onclose = (event) => {
        console.log('🔌 WebSocket CLOSED');
        console.log('   Code:', event.code);
        console.log('   Reason:', event.reason || 'No reason provided');
        console.log('   Clean:', event.wasClean);
        
        if (this.onClose) {
          this.onClose(event);
        }
        
        // Don't reconnect if closed intentionally
        if (this.intentionalClose) {
          console.log('   Intentional close - not reconnecting');
          return;
        }
        
        // Attempt reconnection if not max attempts
        if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
          this.reconnect();
        } else if (this.reconnectAttempts >= this.maxReconnectAttempts) {
          console.error('❌ Max reconnection attempts reached. Please refresh the page.');
        }
      };
    } catch (error) {
      console.error('❌ Failed to create WebSocket:', error);
      if (this.onError) {
        this.onError(error);
      }
    }
  }

  reconnect() {
    this.reconnectAttempts++;
    console.log(`🔄 Reconnecting... (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
    console.log(`   Waiting ${this.reconnectDelay}ms before retry`);
    
    setTimeout(() => {
      this.connect();
    }, this.reconnectDelay);
    
    // Exponential backoff
    this.reconnectDelay = Math.min(this.reconnectDelay * 2, 30000);
  }

  sendMessage(message) {
    if (!this.ws) {
      console.error('❌ WebSocket not initialized');
      return false;
    }

    if (this.ws.readyState !== WebSocket.OPEN) {
      console.error('❌ WebSocket not open. ReadyState:', this.ws.readyState);
      console.error('   0=CONNECTING, 1=OPEN, 2=CLOSING, 3=CLOSED');
      return false;
    }

    const data = {
      type: 'message',
      message: message,
    };

    console.log('📤 Sending message:', data);
    this.ws.send(JSON.stringify(data));
    return true;
  }

  sendTyping(isTyping) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type: 'typing',
        is_typing: isTyping,
      }));
    }
  }

  disconnect() {
    if (this.ws) {
      console.log('🔌 Disconnecting WebSocket intentionally...');
      this.intentionalClose = true;
      this.ws.close(1000, 'Client disconnect');
      this.ws = null;
    }
  }

  isConnected() {
    return this.ws && this.ws.readyState === WebSocket.OPEN;
  }
}
