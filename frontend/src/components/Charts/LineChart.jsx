import React from 'react';

const LineChart = ({ data = [], width = 400, height = 300, title = "Line Chart", className = "" }) => {
  const hasData = data && (Array.isArray(data) ? data.length > 0 : data.datasets && data.datasets.length > 0);

  return (
    <div
      className="line-chart"
      data-testid="line-chart"
      data-chart-data={hasData ? JSON.stringify(data) : null}
    >
      <h3 data-testid="chart-title">{title}</h3>
      <div
        className={`chart-container-inner ${className}`}
        data-testid="chart-container"
        style={{ width, height: height || 300, border: '1px solid #ccc', padding: '10px' }}
      >
        {hasData ? (
          <div>
            {Array.isArray(data) ? (
              <div>Data points: {data.length}</div>
            ) : (
              <div>Chart with {data.datasets ? data.datasets.length : 0} datasets</div>
            )}
          </div>
        ) : (
          <div data-testid="chart-no-data">No data available</div>
        )}
      </div>
    </div>
  );
};

export default LineChart;
