import React from 'react';

const LineChart = ({ data = [], width = 400, height = 300 }) => {
  return (
    <div className="line-chart" data-testid="line-chart">
      <h3>Line Chart</h3>
      <div style={{ width, height, border: '1px solid #ccc', padding: '10px' }}>
        {data.length > 0 ? (
          <div>Data points: {data.length}</div>
        ) : (
          <div>No data available</div>
        )}
      </div>
    </div>
  );
};

export default LineChart;
