import React from 'react';
import { WebSocketProvider } from './contexts/WebSocketContext';
import { AnalyticsProvider } from './contexts/AnalyticsContext';
import Dashboard from './components/Dashboard/Dashboard';

function App() {
  return (
    <div className="App">
      <WebSocketProvider>
        <AnalyticsProvider>
          <Dashboard />
        </AnalyticsProvider>
      </WebSocketProvider>
    </div>
  );
}

export default App;
