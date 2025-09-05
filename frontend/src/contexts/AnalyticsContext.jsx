import React, { createContext, useContext, useState, useEffect } from 'react';
import { useWebSocket } from './WebSocketContext';

const AnalyticsContext = createContext();

export const AnalyticsProvider = ({ children }) => {
  const [data, setData] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const { lastMessage } = useWebSocket();

  // Listen for WebSocket messages and update analytics data
  useEffect(() => {
    if (lastMessage) {
      if (lastMessage.type === 'SUCCESS') {
        setLoading(false);
        setError(null);
        setData({
          query: lastMessage.data.query || 'Unknown query',
          results: Array.isArray(lastMessage.data.results) ? lastMessage.data.results : [],
          merchants: Array.isArray(lastMessage.data.merchants) ? lastMessage.data.merchants : [],
          visualization: lastMessage.data.visualization || null,
          sql_query: lastMessage.data.sql_query || null,
          reasoning: Array.isArray(lastMessage.data.reasoning) ? lastMessage.data.reasoning : [],
          status: lastMessage.data.status || 'unknown',
          request_id: lastMessage.data.request_id || null,
          timestamp: new Date().toISOString()
        });
      } else if (lastMessage.type === 'ERROR') {
        setLoading(false);
        setError(lastMessage.data.error || 'An error occurred');
      } else if (lastMessage.type === 'STATUS_UPDATE') {
        if (lastMessage.data.status === 'processing') {
          setLoading(true);
        }
      }
    }
  }, [lastMessage]);

  const fetchAnalytics = async (query) => {
    setLoading(true);
    setError(null);

    // The actual data will come from WebSocket responses
    // This function now just sets loading state
    // The real data update happens in the useEffect above
  };

  const value = {
    data,
    loading,
    error,
    fetchAnalytics
  };

  return (
    <AnalyticsContext.Provider value={value}>
      {children}
    </AnalyticsContext.Provider>
  );
};

export const useAnalytics = () => {
  const context = useContext(AnalyticsContext);
  if (!context) {
    throw new Error('useAnalytics must be used within an AnalyticsProvider');
  }
  return context;
};
