import React from 'react';

const ChartContainer = ({ children, title = "Chart" }) => {
  return (
    <div className="chart-container" data-testid="chart-container">
      <div className="chart-header">
        <h2>{title}</h2>
      </div>
      <div className="chart-content">
        {children}
      </div>
    </div>
  );
};

export default ChartContainer;
