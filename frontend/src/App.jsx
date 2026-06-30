import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, ComposedChart } from 'recharts';
import { Activity, TrendingUp, Calendar, AlertCircle } from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

function App() {
  const [historyData, setHistoryData] = useState([]);
  const [forecastData, setForecastData] = useState([]);
  const [combinedData, setCombinedData] = useState([]);
  const [horizon, setHorizon] = useState(30);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Load initial data
  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const res = await fetch(`${API_BASE}/data`);
      if (!res.ok) throw new Error('Failed to fetch historical data');
      const data = await res.json();
      setHistoryData(data);
      updateCombinedData(data, forecastData);
    } catch (err) {
      console.error(err);
      setError('Impossible de charger les données historiques. Assurez-vous que le backend (FastAPI) est en cours d\'exécution.');
    }
  };

  const runForecast = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/forecast`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ horizon: parseInt(horizon) })
      });
      
      if (!res.ok) throw new Error('Failed to fetch forecast');
      const data = await res.json();
      setForecastData(data);
      updateCombinedData(historyData, data);
    } catch (err) {
      console.error(err);
      setError('Erreur lors de la prévision. Veuillez réessayer.');
    } finally {
      setLoading(false);
    }
  };

  const updateCombinedData = (history, forecast) => {
    // Map history to the chart format
    const formattedHistory = history.map(item => ({
      date: item.ds,
      actual: item.y,
      predicted: null,
      lower: null,
      upper: null
    }));

    // Map forecast to chart format
    const formattedForecast = forecast.map(item => ({
      date: item.ds,
      actual: null,
      predicted: item.yhat,
      lower: item.yhat_lower,
      upper: item.yhat_upper
    }));

    // Combine them and sort by date (string comparison is fine for YYYY-MM-DD)
    const combined = [...formattedHistory, ...formattedForecast].sort((a, b) => 
      a.date.localeCompare(b.date)
    );
    
    setCombinedData(combined);
  };

  // Stats calculation
  const lastHistoryValue = historyData.length > 0 ? historyData[historyData.length - 1].y : 0;
  const avgForecast = forecastData.length > 0 
    ? (forecastData.reduce((acc, curr) => acc + curr.yhat, 0) / forecastData.length)
    : 0;

  return (
    <>
      <header className="header">
        <h1>GAB Liquidity Dashboard</h1>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', color: 'var(--text-muted)' }}>
          <Activity size={20} />
          <span>Status: En Ligne</span>
        </div>
      </header>

      <main className="main-content">
        <aside className="controls glass-panel">
          <h2>Contrôles de Prévision</h2>
          
          <div className="form-group">
            <label htmlFor="horizon">Horizon de prévision (Jours)</label>
            <input 
              id="horizon"
              type="number" 
              className="input-field" 
              value={horizon}
              onChange={(e) => setHorizon(e.target.value)}
              min="1"
              max="365"
            />
          </div>

          <button 
            className="btn" 
            onClick={runForecast} 
            disabled={loading}
          >
            {loading ? (
              <><span className="loader"></span> Calcul en cours...</>
            ) : (
              'Générer la prévision'
            )}
          </button>

          {error && (
            <div style={{ marginTop: '1rem', color: '#ef4444', fontSize: '0.875rem', display: 'flex', gap: '0.5rem', alignItems: 'flex-start' }}>
              <AlertCircle size={16} style={{ flexShrink: 0, marginTop: '2px' }} />
              <p>{error}</p>
            </div>
          )}
        </aside>

        <section className="visualization">
          <div className="stats-grid">
            <div className="stat-card">
              <span className="stat-label">Total Transactions (Historique)</span>
              <span className="stat-value">{historyData.length}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Dernier Retrait Enregistré</span>
              <span className="stat-value">{lastHistoryValue > 0 ? lastHistoryValue.toLocaleString('fr-FR') : '--'}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Prévision Moyenne (Sur {horizon}j)</span>
              <span className="stat-value">{avgForecast > 0 ? Math.round(avgForecast).toLocaleString('fr-FR') : '--'}</span>
            </div>
          </div>

          <div className="glass-panel" style={{ padding: '1.5rem' }}>
            <h2 style={{ marginBottom: '1.5rem', fontSize: '1.25rem', fontWeight: 600 }}>Évolution de la Demande en Liquidité</h2>
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={combinedData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorActual" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#818cf8" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#818cf8" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
                  <XAxis 
                    dataKey="date" 
                    stroke="var(--text-muted)" 
                    tick={{ fill: 'var(--text-muted)', fontSize: 12 }}
                    tickMargin={10}
                    minTickGap={30}
                  />
                  <YAxis 
                    stroke="var(--text-muted)" 
                    tick={{ fill: 'var(--text-muted)', fontSize: 12 }}
                    tickFormatter={(value) => new Intl.NumberFormat('fr-FR', { notation: "compact", compactDisplay: "short" }).format(value)}
                  />
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'var(--panel)', border: '1px solid var(--border)', borderRadius: '8px', color: 'var(--text)' }}
                    itemStyle={{ color: 'var(--text)' }}
                    labelStyle={{ color: 'var(--text-muted)', marginBottom: '0.5rem' }}
                  />
                  <Legend wrapperStyle={{ paddingTop: '20px' }} />
                  
                  {/* Historical Data Line */}
                  <Area type="monotone" dataKey="actual" name="Demande Réelle" stroke="#818cf8" fillOpacity={1} fill="url(#colorActual)" strokeWidth={2} />
                  
                  {/* Forecast Line */}
                  <Line type="monotone" dataKey="predicted" name="Prévision Prophet" stroke="#14b8a6" strokeWidth={3} dot={false} strokeDasharray="5 5" />
                  
                  {/* Confidence Interval (Optional: tricky with composed chart, often done with Area) */}
                  <Area type="monotone" dataKey="upper" fill="#14b8a6" stroke="none" fillOpacity={0.1} />
                  <Area type="monotone" dataKey="lower" fill="var(--bg)" stroke="none" fillOpacity={1} /> 
                  {/* To properly do confidence intervals we'd use a stacked area or custom shape, but simple lines are fine */}
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </div>
        </section>
      </main>
    </>
  );
}

export default App;
