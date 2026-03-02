import { useState, useEffect } from 'react';

const BASE = '/api/portfolio';

async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export function usePortfolio() {
  const [summary, setSummary] = useState(null);
  const [bySector, setBySector] = useState([]);
  const [byMarketCap, setByMarketCap] = useState([]);
  const [topPerformers, setTopPerformers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      fetchJSON(`${BASE}/summary`),
      fetchJSON(`${BASE}/by-sector`),
      fetchJSON(`${BASE}/by-marketcap`),
      fetchJSON(`${BASE}/top-performers`),
    ])
      .then(([s, sec, mc, tp]) => {
        setSummary(s);
        setBySector(sec);
        setByMarketCap(mc);
        setTopPerformers(tp);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return { summary, bySector, byMarketCap, topPerformers, loading, error };
}
