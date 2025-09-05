import React from 'react';

const BarChart = ({ data = [], width = 400, height = 300, title = "Bar Chart", className = "" }) => {
  const hasData = data && (Array.isArray(data) ? data.length > 0 : data.datasets && data.datasets.length > 0);

  return (
    <div
      className="bar-chart"
      data-testid="bar-chart"
      style={height ? { height: `${height}px` } : {}}
    >
      <h3 data-testid="chart-title">{title}</h3>
      <div
        className={`chart-container-inner ${className}`}
        data-testid="chart-container"
        style={{ width, height: height || 300, border: '1px solid #ccc', padding: '10px' }}
      >
        {hasData ? (
          <div data-chart-data={JSON.stringify(data)}>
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

export default BarChart;
