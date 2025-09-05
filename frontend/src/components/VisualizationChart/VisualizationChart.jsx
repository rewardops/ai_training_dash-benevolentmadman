import React from 'react';
import {
  Chart as ChartJS,
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Pie, Bar, Line } from 'react-chartjs-2';

// Register Chart.js components
ChartJS.register(
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const VisualizationChart = ({ data, visualization }) => {
  if (!data || !data.results || !visualization || !Array.isArray(data.results) || data.results.length === 0) {
    return null;
  }

  const results = data.results;

  // Helper function to generate colors
  const generateColors = (count) => {
    const colors = [
      'rgba(54, 162, 235, 0.8)',
      'rgba(255, 99, 132, 0.8)',
      'rgba(255, 205, 86, 0.8)',
      'rgba(75, 192, 192, 0.8)',
      'rgba(153, 102, 255, 0.8)',
      'rgba(255, 159, 64, 0.8)',
      'rgba(199, 199, 199, 0.8)',
      'rgba(83, 102, 255, 0.8)',
      'rgba(255, 99, 255, 0.8)',
      'rgba(99, 255, 132, 0.8)'
    ];

    return Array.from({ length: count }, (_, i) => colors[i % colors.length]);
  };

  // Helper function to extract numeric values
  const extractNumericValue = (value) => {
    if (typeof value === 'number') {
      return value;
    }
    if (typeof value === 'string') {
      // Remove currency symbols and commas
      const numStr = value.replace(/[$,]/g, '');
      const num = parseFloat(numStr);
      return isNaN(num) ? 0 : num;
    }
    return 0;
  };

  const createChartData = () => {
    const config = visualization.config;

    switch (visualization.type) {
      case 'pie':
        const pieLabels = results.map(item => item[config.label] || 'Unknown');
        const pieValues = results.map(item => extractNumericValue(item[config.value]));

        return {
          labels: pieLabels,
          datasets: [
            {
              data: pieValues,
              backgroundColor: generateColors(pieLabels.length),
              borderWidth: 2,
              borderColor: '#fff'
            }
          ]
        };

      case 'bar':
        const barLabels = results.map(item => item[config.x_axis] || 'Unknown');
        const barValues = results.map(item => extractNumericValue(item[config.y_axis]));

        return {
          labels: barLabels,
          datasets: [
            {
              label: config.y_axis.replace(/_/g, ' ').toUpperCase(),
              data: barValues,
              backgroundColor: generateColors(barLabels.length),
              borderWidth: 1
            }
          ]
        };

      case 'line':
        const lineLabels = results.map(item => item[config.x_axis] || 'Unknown');
        const lineValues = results.map(item => extractNumericValue(item[config.y_axis]));

        return {
          labels: lineLabels,
          datasets: [
            {
              label: config.y_axis.replace(/_/g, ' ').toUpperCase(),
              data: lineValues,
              borderColor: 'rgba(54, 162, 235, 1)',
              backgroundColor: 'rgba(54, 162, 235, 0.2)',
              tension: 0.1,
              fill: false
            }
          ]
        };

      default:
        return null;
    }
  };

  const chartData = createChartData();
  if (!chartData) return null;

  const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      title: {
        display: true,
        text: visualization.config.title || 'Data Visualization',
        font: {
          size: 16,
          weight: 'bold'
        }
      },
      legend: {
        display: true,
        position: 'bottom'
      }
    }
  };

  const renderChart = () => {
    switch (visualization.type) {
      case 'pie':
        return (
          <Pie
            data={chartData}
            options={{
              ...commonOptions,
              plugins: {
                ...commonOptions.plugins,
                legend: {
                  ...commonOptions.plugins.legend,
                  position: 'right'
                }
              }
            }}
          />
        );
      case 'bar':
        return (
          <Bar
            data={chartData}
            options={{
              ...commonOptions,
              scales: {
                y: {
                  beginAtZero: true
                }
              }
            }}
          />
        );
      case 'line':
        return (
          <Line
            data={chartData}
            options={{
              ...commonOptions,
              scales: {
                y: {
                  beginAtZero: true
                }
              }
            }}
          />
        );
      default:
        return <div>Unsupported chart type: {visualization.type}</div>;
    }
  };

  return (
    <div className="visualization-chart" style={{ height: '400px', marginBottom: '20px' }}>
      {renderChart()}
    </div>
  );
};

export default VisualizationChart;
