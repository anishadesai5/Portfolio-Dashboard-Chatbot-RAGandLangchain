import {
  PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer,
} from 'recharts';
import styles from './SectorPieChart.module.css';

const COLORS = [
  '#4f81e1', '#e06c5a', '#5ac8a0', '#f4a942',
  '#a78bfa', '#34d399', '#f87171', '#60a5fa',
];

const fmt = (v) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(v);

const renderLabel = ({ name, percentageOfPortfolio }) =>
  `${name} ${percentageOfPortfolio.toFixed(1)}%`;

export default function SectorPieChart({ data }) {
  if (!data || data.length === 0) return <p className={styles.empty}>No data</p>;

  const chartData = data.map((d) => ({ name: d.sector, value: d.totalValue, pct: d.percentageOfPortfolio }));

  return (
    <div className={styles.card}>
      <h2 className={styles.title}>Sector Allocation</h2>
      <ResponsiveContainer width="100%" height={320}>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            outerRadius={110}
            dataKey="value"
            label={({ name, pct }) => `${name} ${pct.toFixed(1)}%`}
            labelLine={false}
          >
            {chartData.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip formatter={(v) => fmt(v)} />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
