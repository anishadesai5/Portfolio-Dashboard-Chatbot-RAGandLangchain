import styles from './TopStocksTable.module.css';

const fmtCurrency = (v) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 2 }).format(v);

const fmtPct = (v) => `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`;

export default function TopStocksTable({ data }) {
  if (!data || data.length === 0) return <p className={styles.empty}>No data</p>;

  return (
    <div className={styles.card}>
      <h2 className={styles.title}>Top Performers</h2>
      <table className={styles.table}>
        <thead>
          <tr>
            <th>Ticker</th>
            <th>Live Price</th>
            <th>Gain / Loss %</th>
            <th>Current Value</th>
            <th>Sector</th>
          </tr>
        </thead>
        <tbody>
          {data.map((h) => (
            <tr key={h.ticker}>
              <td className={styles.ticker}>{h.ticker}</td>
              <td>{fmtCurrency(h.livePrice)}</td>
              <td className={h.gainLossPct >= 0 ? styles.positive : styles.negative}>
                {fmtPct(h.gainLossPct)}
              </td>
              <td>{fmtCurrency(h.currentValue)}</td>
              <td className={styles.sector}>{h.sector}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
