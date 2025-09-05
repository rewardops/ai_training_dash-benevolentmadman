/**
 * Test suite for WebSocket integration
 * Tests real-time communication functionality
 */
import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import '@testing-library/jest-dom';

// This will fail initially since we haven't created the context yet
import { WebSocketProvider, useWebSocket } from '../contexts/WebSocketContext';

// Mock WebSocket
const mockWebSocket = {
  send: jest.fn(),
  close: jest.fn(),
  addEventListener: jest.fn(),
  removeEventListener: jest.fn(),
  readyState: WebSocket.OPEN
};

global.WebSocket = jest.fn(() => mockWebSocket);

// Test component to use WebSocket context
const TestComponent = () => {
  const {
    connectionStatus,
    sendMessage,
    lastMessage,
    error
  } = useWebSocket();

  return (
    <div>
      <div data-testid="connection-status">{connectionStatus}</div>
      <div data-testid="last-message">{JSON.stringify(lastMessage)}</div>
      <div data-testid="error">{error}</div>
      <button
        data-testid="send-message"
        onClick={() => sendMessage({
          type: 'QUERY',
          data: { query: 'test query', request_id: 'test-123' }
        })}
      >
        Send Message
      </button>
    </div>
  );
};

describe('WebSocketContext', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    mockWebSocket.readyState = WebSocket.OPEN;
  });

  test('provides WebSocket context to children', () => {
    // This will fail until we implement WebSocketContext
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    expect(screen.getByTestId('connection-status')).toBeInTheDocument();
    expect(screen.getByTestId('send-message')).toBeInTheDocument();
  });

  test('establishes WebSocket connection', () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    // WebSocket constructor should be called
    expect(WebSocket).toHaveBeenCalledWith(
      expect.stringContaining('ws://localhost:8000/ws')
    );
  });

  test('handles connection states', async () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    // Initially should be connecting or connected
    await waitFor(() => {
      const status = screen.getByTestId('connection-status').textContent;
      expect(['connecting', 'connected']).toContain(status);
    });
  });

  test('sends messages through WebSocket', async () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    const sendButton = screen.getByTestId('send-message');

    act(() => {
      sendButton.click();
    });

    expect(mockWebSocket.send).toHaveBeenCalledWith(
      JSON.stringify({
        type: 'QUERY',
        data: { query: 'test query', request_id: 'test-123' }
      })
    );
  });

  test('receives and processes messages', async () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    const mockMessage = {
      type: 'SUCCESS',
      data: {
        request_id: 'test-123',
        result: { merchants: [] }
      }
    };

    // Simulate receiving a message
    act(() => {
      const messageEvent = new MessageEvent('message', {
        data: JSON.stringify(mockMessage)
      });

      // Find the message event listener and call it
      const messageListener = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message');
      if (messageListener) {
        messageListener[1](messageEvent);
      }
    });

    await waitFor(() => {
      const lastMessage = JSON.parse(
        screen.getByTestId('last-message').textContent
      );
      expect(lastMessage.type).toBe('SUCCESS');
      expect(lastMessage.data.request_id).toBe('test-123');
    });
  });

  test('handles connection errors', async () => {
    // Mock connection error
    mockWebSocket.readyState = WebSocket.CLOSED;

    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    // Simulate error event
    act(() => {
      const errorEvent = new Event('error');
      const errorListener = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'error');
      if (errorListener) {
        errorListener[1](errorEvent);
      }
    });

    await waitFor(() => {
      expect(screen.getByTestId('connection-status')).toHaveTextContent('error');
    });
  });

  test('attempts reconnection on disconnect', async () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    // Simulate close event
    act(() => {
      const closeEvent = new CloseEvent('close');
      const closeListener = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'close');
      if (closeListener) {
        closeListener[1](closeEvent);
      }
    });

    await waitFor(() => {
      expect(screen.getByTestId('connection-status')).toHaveTextContent('disconnected');
    });

    // Should attempt to reconnect after delay
    await waitFor(() => {
      expect(WebSocket).toHaveBeenCalledTimes(2); // Initial + reconnection attempt
    }, { timeout: 6000 }); // Account for reconnection delay
  });
});

describe('WebSocket Hook', () => {
  test('throws error when used outside provider', () => {
    // Suppress console.error for this test
    const consoleSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

    expect(() => {
      render(<TestComponent />);
    }).toThrow('useWebSocket must be used within a WebSocketProvider');

    consoleSpy.mockRestore();
  });

  test('provides correct initial state', () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    // Should start with connecting status
    expect(screen.getByTestId('connection-status')).toHaveTextContent('connecting');
    expect(screen.getByTestId('last-message')).toHaveTextContent('null');
    expect(screen.getByTestId('error')).toHaveTextContent('');
  });
});

describe('WebSocket Message Handling', () => {
  test('handles different message types', async () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    const messageTypes = [
      { type: 'CONNECTION_ACK', data: { client_id: 'test-123' } },
      { type: 'STATUS_UPDATE', data: { status: 'processing', progress: 50 } },
      { type: 'ERROR', data: { error: 'Test error', error_code: 'TEST_ERROR' } }
    ];

    for (const message of messageTypes) {
      act(() => {
        const messageEvent = new MessageEvent('message', {
          data: JSON.stringify(message)
        });

        const messageListener = mockWebSocket.addEventListener.mock.calls
          .find(call => call[0] === 'message');
        if (messageListener) {
          messageListener[1](messageEvent);
        }
      });

      await waitFor(() => {
        const lastMessage = JSON.parse(
          screen.getByTestId('last-message').textContent
        );
        expect(lastMessage.type).toBe(message.type);
      });
    }
  });

  test('handles malformed messages gracefully', async () => {
    render(
      <WebSocketProvider>
        <TestComponent />
      </WebSocketProvider>
    );

    // Send malformed JSON
    act(() => {
      const messageEvent = new MessageEvent('message', {
        data: 'invalid json{'
      });

      const messageListener = mockWebSocket.addEventListener.mock.calls
        .find(call => call[0] === 'message');
      if (messageListener) {
        messageListener[1](messageEvent);
      }
    });

    // Should not crash and should show error
    await waitFor(() => {
      expect(screen.getByTestId('error')).not.toHaveTextContent('');
    });
  });
});
