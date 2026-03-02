import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts';
import styles from './MarketCapChart.module.css';

const COLORS = { Large: '#4f81e1', Mid: '#5ac8a0', Small: '#f4a942' };

const fmt = (v) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', notation: 'compact', maximumFractionDigits: 1 }).format(v);

export default function MarketCapChart({ data }) {
  if (!data || data.length === 0) return <p className={styles.empty}>No data</p>;

  const chartData = data.map((d) => ({
    name: d.marketCap,
    value: d.totalValue,
    pct: d.percentageOfPortfolio,
  }));

  return (
    <div className={styles.card}>
      <h2 className={styles.title}>Market Cap Breakdown</h2>
      <ResponsiveContainer width="100%" height={320}>
        <BarChart data={chartData} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
          <XAxis dataKey="name" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 13 }} />
          <YAxis tickFormatter={fmt} stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} width={72} />
          <Tooltip
            formatter={(v, _, props) => [`${fmt(v)} (${props.payload.pct.toFixed(1)}%)`, 'Value']}
            contentStyle={{ background: '#0f172a', border: '1px solid #334155', borderRadius: 8 }}
            labelStyle={{ color: '#e2e8f0' }}
          />
          <Bar dataKey="value" radius={[6, 6, 0, 0]}>
            {chartData.map((d, i) => (
              <Cell key={i} fill={COLORS[d.name] || '#818cf8'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
