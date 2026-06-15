import React, { useState, useEffect } from 'react';
import { 
  Activity, RefreshCw, Zap, TrendingUp, BarChart2, 
  ChevronDown, ChevronUp, Clock, AlertCircle, Newspaper 
} from 'lucide-react';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);
  const [triggering, setTriggering] = useState(false);
  const [expandedId, setExpandedId] = useState(null);

  const fetchInsights = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/insights?limit=10`);
      if (res.ok) {
        const data = await res.json();
        setInsights(data);
        if (data.length > 0 && expandedId === null) {
          setExpandedId(data[0].insight_id);
        }
      }
    } catch (err) {
      console.error("Failed to fetch insights:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInsights();
  }, []);

  const handleTrigger = async () => {
    setTriggering(true);
    try {
      const res = await fetch(`${API_URL}/trigger-analysis`, { method: 'POST' });
      if (res.ok) {
        alert("Analysis triggered! It runs in the background. Refresh in a few seconds.");
      }
    } catch (err) {
      alert("Failed to connect to backend.");
    } finally {
      setTriggering(false);
    }
  };

  const toggleExpand = (id) => {
    setExpandedId(expandedId === id ? null : id);
  };

  const handleExecuteTrade = async (tradeId) => {
    try {
      const res = await fetch(`${API_URL}/execute-trade/${tradeId}`, { method: 'POST' });
      const data = await res.json();
      if (res.ok) {
        alert(`Trade executed on Alpaca! Order ID: ${data.order_id}`);
        fetchInsights(); // Refresh status
      } else {
        alert(`Failed to execute trade: ${data.detail}`);
        fetchInsights();
      }
    } catch (err) {
      alert("Network error executing trade.");
    }
  };

  return (
    <div className="dashboard">
      <header className="header">
        <div className="header-title">
          <Activity size={24} color="var(--accent)" />
          <span>Macro Strategy Dashboard</span>
        </div>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button className="trigger-btn" onClick={fetchInsights} disabled={loading} style={{ background: 'var(--bg-tertiary)' }}>
            <RefreshCw size={16} className={loading ? 'spin' : ''} />
            Refresh
          </button>
          <button className="trigger-btn" onClick={handleTrigger} disabled={triggering}>
            <Zap size={16} />
            {triggering ? 'Triggering...' : 'Trigger Analysis'}
          </button>
        </div>
      </header>

      <main className="main-content">
        {loading && insights.length === 0 ? (
          <div className="empty-state">
            <RefreshCw size={48} className="spin" />
            <p>Loading insights...</p>
          </div>
        ) : insights.length === 0 ? (
          <div className="empty-state">
            <BarChart2 size={48} />
            <p>No insights found. Trigger an analysis to parse live news.</p>
          </div>
        ) : (
          <div className="insights-grid">
            {insights.map(item => (
              <InsightCard 
                key={item.insight_id} 
                data={item} 
                isExpanded={expandedId === item.insight_id}
                onToggle={() => toggleExpand(item.insight_id)}
                onExecuteTrade={handleExecuteTrade}
              />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

function InsightCard({ data, isExpanded, onToggle, onExecuteTrade }) {
  const { news, macro_insight, trade_ideas, analyzed_at } = data;
  
  // Format cross asset
  let crossAsset = macro_insight.cross_asset_implications;
  if (typeof crossAsset === 'string') {
    try { crossAsset = JSON.parse(crossAsset); } catch (e) {}
  }

  return (
    <div className="insight-card">
      <div className="insight-header" onClick={onToggle}>
        <div className="insight-title">
          <h2>{news.title}</h2>
          <div className="insight-meta">
            <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
              <Newspaper size={14} /> {news.source}
            </span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
              <Clock size={14} /> {new Date(analyzed_at).toLocaleString()}
            </span>
          </div>
        </div>
        <div>
          {isExpanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
        </div>
      </div>

      {isExpanded && (
        <div className="insight-body">
          <div className="section">
            <div className="section-title"><AlertCircle size={16} /> News Parsing</div>
            <div className="grid-2">
              <div className="metric-box">
                <div className="metric-label">Core Fact</div>
                <div className="metric-value">{macro_insight.core_fact}</div>
              </div>
              <div className="metric-box">
                <div className="metric-label">Directional Surprise</div>
                <div className="metric-value" style={{ color: 'var(--accent)' }}>
                  {macro_insight.directional_surprise}
                </div>
              </div>
            </div>
          </div>

          <div className="section">
            <div className="section-title"><TrendingUp size={16} /> Affected Indicators</div>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>Indicator</th>
                    <th>Direction</th>
                    <th>Magnitude</th>
                    <th>Horizon</th>
                  </tr>
                </thead>
                <tbody>
                  {(macro_insight.directly_affected_indicators || []).map((ind, i) => (
                    <tr key={i}>
                      <td><strong>{ind.indicator}</strong></td>
                      <td>
                        <span className={`badge ${ind.expected_direction?.toLowerCase()}`}>
                          {ind.expected_direction}
                        </span>
                      </td>
                      <td>{ind.expected_magnitude_bps_or_pct}</td>
                      <td>{ind.time_horizon}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="section">
            <div className="section-title"><BarChart2 size={16} /> Cross Asset Implications</div>
            <div className="grid-2">
              {typeof crossAsset === 'object' && crossAsset !== null ? (
                Object.entries(crossAsset).map(([asset, rationaleVal]) => {
                  let direction = null;
                  let rationaleText = rationaleVal;
                  
                  if (typeof rationaleVal === 'object' && rationaleVal !== null) {
                    direction = rationaleVal.direction || rationaleVal.expected_direction || rationaleVal.call;
                    rationaleText = rationaleVal.rationale || rationaleVal.reasoning || JSON.stringify(rationaleVal);
                  }
                  
                  return (
                  <div key={asset} className="metric-box">
                    <div className="metric-label">{asset}</div>
                    <div className="metric-value" style={{ fontSize: '0.875rem' }}>
                      {direction && <span className={`badge ${direction.toLowerCase()}`} style={{marginRight: '8px'}}>{direction}</span>}
                      {rationaleText}
                    </div>
                  </div>
                  );
                })
              ) : (
                <div className="metric-box" style={{ gridColumn: '1 / -1' }}>{crossAsset}</div>
              )}
            </div>
          </div>

          <div className="section">
            <div className="section-title"><Zap size={16} /> Actionable Trade Ideas</div>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>Instrument</th>
                    <th>US Proxy</th>
                    <th>Direction</th>
                    <th>Entry</th>
                    <th>Target</th>
                    <th>Stop</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {(trade_ideas || []).map((trade, i) => (
                    <tr key={i}>
                      <td>
                        <strong>{trade.instrument}</strong><br/>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{trade.thesis}</span>
                      </td>
                      <td><strong>{trade.us_ticker || 'N/A'}</strong></td>
                      <td>
                        <span className={`badge ${trade.direction?.toLowerCase()}`}>
                          {trade.direction}
                        </span>
                      </td>
                      <td>{trade.entry}</td>
                      <td>{trade.target}</td>
                      <td>{trade.stop}</td>
                      <td>
                        {trade.execution_status === 'FILLED' ? (
                          <span className="badge up">FILLED</span>
                        ) : trade.execution_status === 'FAILED' ? (
                          <span className="badge down">FAILED</span>
                        ) : (
                          <button 
                            className="execute-btn" 
                            onClick={(e) => { e.stopPropagation(); onExecuteTrade(trade.id); }}
                            disabled={!trade.us_ticker}
                          >
                            Execute
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="section">
            <div className="section-title"><Activity size={16} /> Second Order Effects</div>
            <div className="callout">
              {macro_insight.second_order_effects}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
