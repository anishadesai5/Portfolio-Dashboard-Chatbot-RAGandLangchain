import { usePortfolio } from './hooks/usePortfolio';
import SectorPieChart from './components/SectorPieChart';
import MarketCapChart from './components/MarketCapChart';
import TopStocksTable from './components/TopStocksTable';
import ChatWidget from './components/ChatWidget';
import './App.css';

const fmtCurrency = (v) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(v);

const fmtPct = (v) => `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`;

export default function App() {
  const { summary, bySector, byMarketCap, topPerformers, loading, error } = usePortfolio();

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <h1 className="app-title">Portfolio Dashboard</h1>
          {summary && (
            <div className="summary-pills">
              <span className="pill">
                <span className="pill-label">Value</span>
                <span className="pill-value">{fmtCurrency(summary.totalCurrentValue)}</span>
              </span>
              <span className="pill">
                <span className="pill-label">Cost</span>
                <span className="pill-value">{fmtCurrency(summary.totalCostBasis)}</span>
              </span>
              <span className={`pill ${summary.totalGainLossPct >= 0 ? 'positive' : 'negative'}`}>
                <span className="pill-label">Return</span>
                <span className="pill-value">{fmtPct(summary.totalGainLossPct)}</span>
              </span>
              <span className="pill">
                <span className="pill-label">Holdings</span>
                <span className="pill-value">{summary.holdingCount}</span>
              </span>
            </div>
          )}
        </div>
      </header>

      <main className="main">
        {loading && <p className="status">Loading portfolio data…</p>}
        {error && <p className="status error">Error: {error}</p>}

        {!loading && !error && (
          <>
            <div className="charts-row">
              <SectorPieChart data={bySector} />
              <MarketCapChart data={byMarketCap} />
            </div>
            <div className="table-row">
              <TopStocksTable data={topPerformers} />
            </div>
          </>
        )}
      </main>

      <ChatWidget />
    </div>
  );
}
