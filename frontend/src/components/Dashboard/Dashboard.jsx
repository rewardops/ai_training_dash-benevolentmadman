import React, { useState } from 'react';
import { useWebSocket } from '../../contexts/WebSocketContext';
import { useAnalytics } from '../../contexts/AnalyticsContext';

const Dashboard = () => {
  const [query, setQuery] = useState('');
  const { connected, sendMessage } = useWebSocket();
  const { data, loading, error, fetchAnalytics } = useAnalytics();

  const handleQuery = async () => {
    if (query.trim()) {
      await fetchAnalytics(query);

      if (connected) {
        sendMessage({
          type: 'query',
          data: { query: query }
        });
      }
    }
  };

  return (
    <div className="dashboard" data-testid="dashboard">
      <h1>AI Analytics Dashboard</h1>

      <div className="query-section">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter your analytics query..."
          data-testid="query-input"
        />
        <button
          onClick={handleQuery}
          disabled={loading}
          data-testid="query-button"
        >
          {loading ? 'Processing...' : 'Query'}
        </button>
      </div>

      <div className="connection-status">
        WebSocket: {connected ? 'Connected' : 'Disconnected'}
      </div>

      {error && (
        <div className="error" data-testid="error-message">
          Error: {error}
        </div>
      )}

      {data && data.results && (
        <div className="results" data-testid="query-results">
          <h3>Query Results</h3>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
