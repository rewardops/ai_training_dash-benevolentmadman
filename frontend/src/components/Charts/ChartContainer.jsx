import React from 'react';

const ChartContainer = ({
  children,
  title = "Chart",
  isLoading = false,
  error = null,
  onRefresh = null,
  className = ""
}) => {
  if (isLoading) {
    return (
      <div className={`chart-container ${className}`} data-testid="chart-container">
        <div className="chart-header">
          <h2>{title}</h2>
        </div>
        <div className="chart-content">
          <div data-testid="loading-spinner" className="loading-spinner">
            Loading chart...
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`chart-container ${className}`} data-testid="chart-container">
        <div className="chart-header">
          <h2>{title}</h2>
        </div>
        <div className="chart-content">
          <div data-testid="chart-error" className="chart-error">
            <div>Failed to load data</div>
            <button
              onClick={onRefresh || (() => {})}
              disabled={!onRefresh}
              aria-label="Retry loading chart"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`chart-container ${className}`} data-testid="chart-container">
      <div className="chart-header">
        <h2>{title}</h2>
        {onRefresh && (
          <button
            onClick={onRefresh}
            aria-label="Refresh chart data"
            className="refresh-button"
          >
            Refresh
          </button>
        )}
      </div>
      <div className="chart-content">
        {children}
      </div>
    </div>
  );
};

export default ChartContainer;
