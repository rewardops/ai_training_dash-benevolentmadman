import React, { useState } from 'react';
import { useWebSocket } from '../../contexts/WebSocketContext';
import { useAnalytics } from '../../contexts/AnalyticsContext';
import VisualizationChart from '../VisualizationChart/VisualizationChart';
import './Dashboard.css';

const Dashboard = () => {
  const [query, setQuery] = useState('');
  const { connected, sendMessage } = useWebSocket();
  const { data, loading, error, fetchAnalytics } = useAnalytics();

  const handleQuery = async () => {
    if (query.trim()) {
      await fetchAnalytics(query);

      if (connected) {
        const requestId = Date.now().toString();
        sendMessage({
          type: 'QUERY',
          data: {
            query: query,
            request_id: requestId
          }
        });
      }
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleQuery();
    }
  };

  return (
    <div className="dashboard" data-testid="dashboard-container">
      <h1>AI Analytics Dashboard</h1>

      <div className="query-section" data-testid="query-input-section">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask me anything about your data..."
          data-testid="query-input"
        />
        <button
          onClick={handleQuery}
          disabled={loading}
          data-testid="query-button"
          aria-label="Send query"
        >
          {loading ? 'Processing...' : 'Send Query'}
        </button>
      </div>

      <div className="connection-status" data-testid="connection-status">
        {connected ? 'Connected' : 'Disconnected'}
      </div>

      <div className="analytics-display" data-testid="analytics-display">
        {data && data.results && Array.isArray(data.results) && data.results.length > 0 && (
          <div className="results-section">
            <h3>Query Results</h3>

            {/* Render Chart if visualization config is provided */}
            {data.visualization && (
              <div className="chart-section">
                <VisualizationChart data={data} visualization={data.visualization} />
              </div>
            )}

            {/* Render Data Table */}
            <div className="data-table-section">
              <h4>Data Details</h4>
              <div className="table-container" style={{ maxHeight: '400px', overflowY: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                  <thead>
                    <tr style={{ backgroundColor: '#f5f5f5' }}>
                      {data.results.length > 0 && Object.keys(data.results[0]).map(key => (
                        <th key={key} style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left' }}>
                          {key.replace(/_/g, ' ').toUpperCase()}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.results.map((row, index) => (
                      <tr key={index}>
                        {Object.values(row).map((value, valueIndex) => (
                          <td key={valueIndex} style={{ padding: '8px', border: '1px solid #ddd' }}>
                            {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Show SQL Query if available */}
            {data.sql_query && (
              <div className="sql-section" style={{ marginTop: '20px' }}>
                <h4>Generated SQL Query</h4>
                <pre style={{
                  backgroundColor: '#f8f8f8',
                  padding: '10px',
                  borderRadius: '4px',
                  overflow: 'auto',
                  fontSize: '12px'
                }}>
                  {data.sql_query}
                </pre>
              </div>
            )}

            {/* Show reasoning if available */}
            {data.reasoning && Array.isArray(data.reasoning) && data.reasoning.length > 0 && (
              <div className="reasoning-section" style={{ marginTop: '20px' }}>
                <h4>Processing Steps</h4>
                <ul style={{ backgroundColor: '#f9f9f9', padding: '10px', borderRadius: '4px' }}>
                  {data.reasoning.map((step, index) => (
                    <li key={index} style={{ marginBottom: '5px' }}>{step}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {/* Show raw data if results is not an array or for debugging */}
        {data && (!data.results || !Array.isArray(data.results)) && (
          <div className="debug-section">
            <h3>Debug: Raw Response Data</h3>
            <pre style={{
              backgroundColor: '#f8f8f8',
              padding: '10px',
              borderRadius: '4px',
              overflow: 'auto',
              fontSize: '12px'
            }}>
              {JSON.stringify(data, null, 2)}
            </pre>
          </div>
        )}

        {/* Show loading state */}
        {loading && (
          <div className="loading">
            Processing your query...
          </div>
        )}

        {/* Show when no data */}
        {!loading && !data && (
          <div className="no-data">
            <p>Enter a query above to see analytics results</p>
          </div>
        )}
      </div>

      <div className="merchant-performance" data-testid="merchant-performance">
        <h2>Top Performing Merchants</h2>
        <div className="merchant-list">
          {/* Placeholder for merchant performance data */}
          <p>Merchant performance data will be displayed here</p>
        </div>
      </div>

      {error && (
        <div className="error" data-testid="error-message">
          Error: {error}
        </div>
      )}

      {error && (
        <div className="connection-error" data-testid="connection-error">
          Connection Error
        </div>
      )}
    </div>
  );
};

export default Dashboard;
