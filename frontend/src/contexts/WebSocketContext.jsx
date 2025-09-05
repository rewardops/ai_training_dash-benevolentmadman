import React, { createContext, useContext, useEffect, useState } from 'react';

const WebSocketContext = createContext();

export const WebSocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [connected, setConnected] = useState(false);
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    // Placeholder WebSocket connection
    const mockSocket = {
      send: (message) => console.log('Mock send:', message),
      close: () => console.log('Mock close'),
      readyState: 1 // WebSocket.OPEN
    };

    setSocket(mockSocket);
    setConnected(true);

    return () => {
      if (mockSocket) {
        mockSocket.close();
      }
    };
  }, []);

  const sendMessage = (message) => {
    if (socket && connected) {
      socket.send(JSON.stringify(message));
    }
  };

  const value = {
    socket,
    connected,
    messages,
    sendMessage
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
