/**
 * Test suite for main Dashboard component
 * Tests component rendering and basic functionality
 */
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

// This will fail initially since we haven't created the components yet
import Dashboard from '../components/Dashboard/Dashboard';
import { WebSocketProvider } from '../contexts/WebSocketContext';
import { AnalyticsProvider } from '../contexts/AnalyticsContext';

// Mock WebSocket for testing
const mockWebSocket = {
  send: jest.fn(),
  close: jest.fn(),
  addEventListener: jest.fn(),
  removeEventListener: jest.fn(),
  readyState: WebSocket.OPEN
};

// Mock WebSocket constructor
global.WebSocket = jest.fn(() => mockWebSocket);

describe('Dashboard Component', () => {
  const renderDashboard = () => {
    return render(
      <WebSocketProvider>
        <AnalyticsProvider>
          <Dashboard />
        </AnalyticsProvider>
      </WebSocketProvider>
    );
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders dashboard component', () => {
    // This will fail until we implement the Dashboard component
    renderDashboard();

    expect(screen.getByTestId('dashboard-container')).toBeInTheDocument();
    expect(screen.getByText('AI Analytics Dashboard')).toBeInTheDocument();
  });

  test('renders query input section', () => {
    renderDashboard();

    expect(screen.getByTestId('query-input-section')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Ask me anything about your data...')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /send query/i })).toBeInTheDocument();
  });

  test('renders analytics display area', () => {
    renderDashboard();

    expect(screen.getByTestId('analytics-display')).toBeInTheDocument();
    expect(screen.getByTestId('charts-container')).toBeInTheDocument();
  });

  test('renders merchant performance section', () => {
    renderDashboard();

    expect(screen.getByTestId('merchant-performance')).toBeInTheDocument();
    expect(screen.getByText('Top Performing Merchants')).toBeInTheDocument();
  });

  test('renders real-time status indicator', () => {
    renderDashboard();

    expect(screen.getByTestId('connection-status')).toBeInTheDocument();
    expect(screen.getByText('Connected')).toBeInTheDocument();
  });
});

describe('Dashboard Query Functionality', () => {
  const renderDashboard = () => {
    return render(
      <WebSocketProvider>
        <AnalyticsProvider>
          <Dashboard />
        </AnalyticsProvider>
      </WebSocketProvider>
    );
  };

  test('handles query input and submission', async () => {
    const user = userEvent.setup();
    renderDashboard();

    const queryInput = screen.getByPlaceholderText('Ask me anything about your data...');
    const submitButton = screen.getByRole('button', { name: /send query/i });

    // Type query
    await user.type(queryInput, 'Show me top 5 merchants by revenue');
    expect(queryInput).toHaveValue('Show me top 5 merchants by revenue');

    // Submit query
    await user.click(submitButton);

    // Should show processing state
    await waitFor(() => {
      expect(screen.getByTestId('query-processing')).toBeInTheDocument();
    });

    // WebSocket should be called
    expect(mockWebSocket.send).toHaveBeenCalledWith(
      JSON.stringify({
        type: 'QUERY',
        data: {
          query: 'Show me top 5 merchants by revenue',
          request_id: expect.any(String)
        }
      })
    );
  });

  test('handles empty query submission', async () => {
    const user = userEvent.setup();
    renderDashboard();

    const submitButton = screen.getByRole('button', { name: /send query/i });

    // Submit empty query
    await user.click(submitButton);

    // Should show validation error
    expect(screen.getByText('Please enter a query')).toBeInTheDocument();
    expect(mockWebSocket.send).not.toHaveBeenCalled();
  });

  test('displays query results', async () => {
    renderDashboard();

    // Simulate WebSocket message with results
    const mockResults = {
      type: 'SUCCESS',
      data: {
        request_id: 'test-123',
        result: {
          merchants: [
            { name: 'NLI Solutions', value: 7074066.55, type: 'Standard' },
            { name: 'Impact', value: 8249101.60, type: 'Affiliate' }
          ]
        },
        visualization: {
          type: 'bar_chart',
          config: { title: 'Top Merchants' }
        }
      }
    };

    // This will fail until we implement result handling
    act(() => {
      const messageEvent = new MessageEvent('message', {
        data: JSON.stringify(mockResults)
      });
      mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message')[1](messageEvent);
    });

    await waitFor(() => {
      expect(screen.getByTestId('query-results')).toBeInTheDocument();
      expect(screen.getByText('NLI Solutions')).toBeInTheDocument();
      expect(screen.getByText('Impact')).toBeInTheDocument();
    });
  });
});

describe('Dashboard Error Handling', () => {
  const renderDashboard = () => {
    return render(
      <WebSocketProvider>
        <AnalyticsProvider>
          <Dashboard />
        </AnalyticsProvider>
      </WebSocketProvider>
    );
  };

  test('handles WebSocket connection errors', async () => {
    // Mock connection failure
    mockWebSocket.readyState = WebSocket.CLOSED;

    renderDashboard();

    await waitFor(() => {
      expect(screen.getByTestId('connection-status')).toHaveTextContent('Disconnected');
      expect(screen.getByTestId('connection-error')).toBeInTheDocument();
    });
  });

  test('handles query errors', async () => {
    renderDashboard();

    // Simulate WebSocket error message
    const mockError = {
      type: 'ERROR',
      data: {
        request_id: 'test-123',
        error: 'Database connection failed',
        error_code: 'DB_CONNECTION_ERROR'
      }
    };

    act(() => {
      const messageEvent = new MessageEvent('message', {
        data: JSON.stringify(mockError)
      });
      mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message')[1](messageEvent);
    });

    await waitFor(() => {
      expect(screen.getByTestId('error-message')).toBeInTheDocument();
      expect(screen.getByText('Database connection failed')).toBeInTheDocument();
    });
  });

  test('handles network errors gracefully', async () => {
    renderDashboard();

    // Simulate network error
    act(() => {
      const errorEvent = new Event('error');
      mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'error')[1](errorEvent);
    });

    await waitFor(() => {
      expect(screen.getByTestId('network-error')).toBeInTheDocument();
      expect(screen.getByText(/connection error/i)).toBeInTheDocument();
    });
  });
});
