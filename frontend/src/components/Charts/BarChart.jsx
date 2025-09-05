import React from 'react';

const BarChart = ({ data = [], width = 400, height = 300 }) => {
  return (
    <div className="bar-chart" data-testid="bar-chart">
      <h3>Bar Chart</h3>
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

export default BarChart;
