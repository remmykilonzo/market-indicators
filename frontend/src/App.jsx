import { useState, useEffect } from 'react';
import Plotly from 'plotly.js-dist-min';
import factory from 'react-plotly.js/factory';
const Plot = (factory.default || factory)(Plotly);
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function GaugePanel({ title, value, max = 100, color = "#3b82f6" }) {
  return (
    <div className="panel">
      <h2>{title}</h2>
      <div className="gauge-wrapper">
        <Plot
          data={[
            {
              type: "indicator",
              mode: "gauge+number",
              value: value,
              number: { suffix: max === 100 ? "%" : "", font: { color: "#f8fafc", family: "Inter", size: 40 } },
              gauge: {
                axis: { range: [null, max], tickwidth: 1, tickcolor: "#94a3b8" },
                bar: { color: color, thickness: 0.3 },
                bgcolor: "rgba(30, 41, 59, 0.5)",
                borderwidth: 0,
                bordercolor: "transparent",
                steps: [
                  { range: [0, max * 0.5], color: "rgba(16, 185, 129, 0.1)" },
                  { range: [max * 0.5, max * 0.8], color: "rgba(245, 158, 11, 0.1)" },
                  { range: [max * 0.8, max], color: "rgba(239, 68, 68, 0.1)" }
                ],
              }
            }
          ]}
          layout={{
            width: 250,
            height: 200,
            margin: { t: 25, r: 25, l: 25, b: 25 },
            paper_bgcolor: "transparent",
            font: { color: "#f8fafc", family: "Inter" }
          }}
          config={{ displayModeBar: false }}
        />
      </div>
    </div>
  );
}

function App() {
  const [metrics, setMetrics] = useState({
    level_1_overall: 0,
    m_cm: 0,
    level_3: { dgs10: 0 }
  });

  const fetchData = async () => {
    try {
      // Step 1: Run ETL for FRED
      await axios.post(`${API_URL}/etl/fred`);
      
      // Step 2: Calculate Aggregations
      await axios.post(`${API_URL}/aggregate`);
      
      // Step 3: Fetch the latest results
      const res = await axios.get(`${API_URL}/metrics/latest`);
      setMetrics(res.data);
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };

  useEffect(() => {
    fetchData();
    // Poll every 5 minutes
    const interval = setInterval(fetchData, 300000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="dashboard-container">
      <header className="header">
        <h1>Antigravity Risk Dashboard</h1>
        <p>Real-time systemic risk monitoring</p>
      </header>

      <div className="grid-level-1">
        <GaugePanel 
          title="Overall Economic Health (Level 1)" 
          value={metrics.level_1_overall} 
          color="#10b981" 
        />
      </div>

      <div className="grid-level-2">
        <GaugePanel 
          title="Multiple Compression Meter (M_cm)" 
          value={metrics.m_cm} 
          color="#ef4444" 
        />
        <GaugePanel 
          title="Earnings Recession Meter (M_er)" 
          value={0} // Placeholder for Phase 3
          color="#f59e0b" 
        />
      </div>

      <div className="grid-level-3">
        <GaugePanel 
          title="10-Year Yield (FRED: DGS10)" 
          value={metrics.level_3.dgs10} 
          max={10} // Yields usually under 10%
          color="#3b82f6" 
        />
      </div>
    </div>
  );
}

export default App;
