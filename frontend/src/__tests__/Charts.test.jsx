/**
 * Test suite for Chart components
 * Tests chart rendering and data visualization
 */
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';

// This will fail initially since we haven't created the components yet
import BarChart from '../components/Charts/BarChart';
import LineChart from '../components/Charts/LineChart';
import PieChart from '../components/Charts/PieChart';
import ChartContainer from '../components/Charts/ChartContainer';

// Mock Chart.js to avoid canvas issues in tests
jest.mock('chart.js', () => ({
  Chart: {
    register: jest.fn(),
  },
  CategoryScale: jest.fn(),
  LinearScale: jest.fn(),
  BarElement: jest.fn(),
  LineElement: jest.fn(),
  PointElement: jest.fn(),
  ArcElement: jest.fn(),
  Title: jest.fn(),
  Tooltip: jest.fn(),
  Legend: jest.fn(),
}));

jest.mock('react-chartjs-2', () => ({
  Bar: ({ data, options, ...props }) => (
    <div data-testid="bar-chart" data-chart-data={JSON.stringify(data)} {...props}>
      Bar Chart
    </div>
  ),
  Line: ({ data, options, ...props }) => (
    <div data-testid="line-chart" data-chart-data={JSON.stringify(data)} {...props}>
      Line Chart
    </div>
  ),
  Pie: ({ data, options, ...props }) => (
    <div data-testid="pie-chart" data-chart-data={JSON.stringify(data)} {...props}>
      Pie Chart
    </div>
  ),
}));

describe('BarChart Component', () => {
  const mockData = {
    labels: ['NLI Solutions', 'Impact', 'Amazon', 'Helix Solutions'],
    datasets: [{
      label: 'Revenue ($)',
      data: [7074066.55, 8249101.60, 4884291.44, 3881934.56],
      backgroundColor: 'rgba(54, 162, 235, 0.6)',
      borderColor: 'rgba(54, 162, 235, 1)',
      borderWidth: 1
    }]
  };

  test('renders bar chart with data', () => {
    // This will fail until we implement BarChart component
    render(<BarChart data={mockData} title="Top Merchants by Revenue" />);

    expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
    expect(screen.getByText('Top Merchants by Revenue')).toBeInTheDocument();
  });

  test('handles empty data gracefully', () => {
    const emptyData = { labels: [], datasets: [] };
    render(<BarChart data={emptyData} title="Empty Chart" />);

    expect(screen.getByTestId('chart-no-data')).toBeInTheDocument();
    expect(screen.getByText('No data available')).toBeInTheDocument();
  });

  test('displays chart title', () => {
    render(<BarChart data={mockData} title="Revenue Analysis" />);

    expect(screen.getByTestId('chart-title')).toBeInTheDocument();
    expect(screen.getByText('Revenue Analysis')).toBeInTheDocument();
  });

  test('applies custom styling', () => {
    render(
      <BarChart
        data={mockData}
        title="Custom Chart"
        className="custom-bar-chart"
        height={400}
      />
    );

    const chartContainer = screen.getByTestId('chart-container');
    expect(chartContainer).toHaveClass('custom-bar-chart');
    expect(chartContainer).toHaveStyle('height: 400px');
  });
});

describe('LineChart Component', () => {
  const mockTimeSeriesData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [{
      label: 'Monthly Revenue',
      data: [1000000, 1200000, 1100000, 1300000, 1250000, 1400000],
      borderColor: 'rgba(255, 99, 132, 1)',
      backgroundColor: 'rgba(255, 99, 132, 0.2)',
      tension: 0.4
    }]
  };

  test('renders line chart with time series data', () => {
    // This will fail until we implement LineChart component
    render(<LineChart data={mockTimeSeriesData} title="Revenue Trend" />);

    expect(screen.getByTestId('line-chart')).toBeInTheDocument();
    expect(screen.getByText('Revenue Trend')).toBeInTheDocument();
  });

  test('handles multiple datasets', () => {
    const multiDataset = {
      labels: ['Q1', 'Q2', 'Q3', 'Q4'],
      datasets: [
        {
          label: 'Standard Orders',
          data: [5000000, 6000000, 5500000, 7000000],
          borderColor: 'rgba(54, 162, 235, 1)',
        },
        {
          label: 'Affiliate Orders',
          data: [3000000, 3500000, 4000000, 4500000],
          borderColor: 'rgba(255, 99, 132, 1)',
        }
      ]
    };

    render(<LineChart data={multiDataset} title="Order Types Comparison" />);

    const chartData = JSON.parse(
      screen.getByTestId('line-chart').getAttribute('data-chart-data')
    );
    expect(chartData.datasets).toHaveLength(2);
    expect(chartData.datasets[0].label).toBe('Standard Orders');
    expect(chartData.datasets[1].label).toBe('Affiliate Orders');
  });
});

describe('PieChart Component', () => {
  const mockPieData = {
    labels: ['Gift Cards', 'Merchandise', 'Experiences', 'Financial'],
    datasets: [{
      data: [45, 30, 15, 10],
      backgroundColor: [
        'rgba(255, 99, 132, 0.8)',
        'rgba(54, 162, 235, 0.8)',
        'rgba(255, 205, 86, 0.8)',
        'rgba(75, 192, 192, 0.8)'
      ]
    }]
  };

  test('renders pie chart with distribution data', () => {
    // This will fail until we implement PieChart component
    render(<PieChart data={mockPieData} title="Product Category Distribution" />);

    expect(screen.getByTestId('pie-chart')).toBeInTheDocument();
    expect(screen.getByText('Product Category Distribution')).toBeInTheDocument();
  });

  test('displays legend', () => {
    render(<PieChart data={mockPieData} title="Categories" showLegend={true} />);

    expect(screen.getByTestId('chart-legend')).toBeInTheDocument();
    expect(screen.getByText('Gift Cards')).toBeInTheDocument();
    expect(screen.getByText('Merchandise')).toBeInTheDocument();
  });
});

describe('ChartContainer Component', () => {
  test('renders chart container with loading state', () => {
    // This will fail until we implement ChartContainer component
    render(
      <ChartContainer
        title="Test Chart"
        isLoading={true}
        error={null}
      >
        <div>Chart Content</div>
      </ChartContainer>
    );

    expect(screen.getByTestId('chart-container')).toBeInTheDocument();
    expect(screen.getByTestId('loading-spinner')).toBeInTheDocument();
    expect(screen.getByText('Loading chart...')).toBeInTheDocument();
  });

  test('renders chart container with error state', () => {
    render(
      <ChartContainer
        title="Test Chart"
        isLoading={false}
        error="Failed to load data"
      >
        <div>Chart Content</div>
      </ChartContainer>
    );

    expect(screen.getByTestId('chart-error')).toBeInTheDocument();
    expect(screen.getByText('Failed to load data')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument();
  });

  test('renders chart content when loaded successfully', () => {
    render(
      <ChartContainer
        title="Test Chart"
        isLoading={false}
        error={null}
      >
        <div data-testid="chart-content">Chart Content</div>
      </ChartContainer>
    );

    expect(screen.getByTestId('chart-content')).toBeInTheDocument();
    expect(screen.getByText('Chart Content')).toBeInTheDocument();
    expect(screen.queryByTestId('loading-spinner')).not.toBeInTheDocument();
    expect(screen.queryByTestId('chart-error')).not.toBeInTheDocument();
  });

  test('handles chart refresh', async () => {
    const mockOnRefresh = jest.fn();

    render(
      <ChartContainer
        title="Test Chart"
        isLoading={false}
        error={null}
        onRefresh={mockOnRefresh}
      >
        <div>Chart Content</div>
      </ChartContainer>
    );

    const refreshButton = screen.getByRole('button', { name: /refresh/i });
    expect(refreshButton).toBeInTheDocument();

    // Click refresh button
    refreshButton.click();
    expect(mockOnRefresh).toHaveBeenCalledTimes(1);
  });
});
