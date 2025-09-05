import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';

const WebSocketContext = createContext();

export const WebSocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('connecting');
  const [lastMessage, setLastMessage] = useState(null);
  const [error, setError] = useState('');

  const connect = useCallback(() => {
    try {
      setConnectionStatus('connecting');
      setError('');

      // In a real app, this would be a real WebSocket connection
      // For now, we'll simulate the connection for testing
      const ws = new WebSocket('ws://localhost:8000/ws');

      ws.onopen = () => {
        setConnectionStatus('connected');
        setSocket(ws);
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          setLastMessage(message);
        } catch (err) {
          setError('Failed to parse message');
        }
      };

      ws.onerror = (err) => {
        setConnectionStatus('error');
        setError('Connection error');
      };

      ws.onclose = () => {
        setConnectionStatus('disconnected');
        setSocket(null);
        // Attempt to reconnect after 3 seconds
        setTimeout(() => {
          if (connectionStatus !== 'connected') {
            connect();
          }
        }, 3000);
      };

    } catch (err) {
      setConnectionStatus('error');
      setError('Failed to create connection');
    }
  }, [connectionStatus]);

  useEffect(() => {
    // For testing, we'll use a mock connection
    if (process.env.NODE_ENV === 'test') {
      const mockSocket = {
        send: (message) => console.log('Mock send:', message),
        close: () => console.log('Mock close'),
        readyState: 1 // WebSocket.OPEN
      };
      setSocket(mockSocket);
      setConnectionStatus('connected');
    } else {
      connect();
    }

    return () => {
      if (socket) {
        socket.close();
      }
    };
  }, []);

  const sendMessage = useCallback((message) => {
    if (socket && connectionStatus === 'connected') {
      socket.send(JSON.stringify(message));
    }
  }, [socket, connectionStatus]);

  const value = {
    socket,
    connectionStatus,
    connected: connectionStatus === 'connected',
    lastMessage,
    error,
    sendMessage,
    connect
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};
