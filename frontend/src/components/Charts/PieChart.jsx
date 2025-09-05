import React from 'react';

const PieChart = ({ data = [], width = 400, height = 300, title = "Pie Chart", showLegend = false, className = "" }) => {
  const hasData = data && (Array.isArray(data) ? data.length > 0 : data.datasets && data.datasets.length > 0);

  // Extract labels for legend from data structure
  const getLegendItems = () => {
    if (Array.isArray(data)) return data.map(item => item.label || item.name);
    if (data.labels) return data.labels;
    return [];
  };

  return (
    <div
      className="pie-chart"
      data-testid="pie-chart"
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
            {showLegend && (
              <div data-testid="chart-legend" className="chart-legend">
                {getLegendItems().map((item, index) => (
                  <div key={index} className="legend-item">
                    {item}
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : (
          <div data-testid="chart-no-data">No data available</div>
        )}
      </div>
    </div>
  );
};

export default PieChart;
