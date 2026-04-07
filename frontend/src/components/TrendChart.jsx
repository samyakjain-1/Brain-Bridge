import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, ReferenceArea } from 'recharts';
import { STATUS_CONFIG } from '../utils/constants';

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload || !payload.length) return null;
  const data = payload[0].payload;
  return (
    <div style={{
      background: 'rgba(17, 24, 39, 0.95)',
      backdropFilter: 'blur(12px)',
      border: '1px solid rgba(255,255,255,0.1)',
      borderRadius: '10px',
      padding: '12px 16px',
      boxShadow: '0 8px 24px rgba(0,0,0,0.5)',
    }}>
      <div style={{ fontSize: '13px', fontWeight: 600, color: '#f1f5f9', marginBottom: '4px' }}>
        Week {data.week_number}
      </div>
      <div style={{ fontSize: '24px', fontWeight: 700, color: STATUS_CONFIG[data.status]?.color || '#f1f5f9' }}>
        {data.cws_score ? Math.round(data.cws_score) : '—'}
      </div>
      <div style={{
        fontSize: '11px',
        fontWeight: 600,
        color: STATUS_CONFIG[data.status]?.color || '#94a3b8',
        textTransform: 'uppercase',
        letterSpacing: '0.5px',
        marginTop: '2px',
      }}>
        {data.status || 'Baseline building'}
      </div>
    </div>
  );
};

export default function TrendChart({ data, height = 300 }) {
  if (!data || data.length === 0) {
    return (
      <div className="trend-container">
        <div className="empty-state">
          <div className="empty-state-icon">📈</div>
          <div className="empty-state-title">No trend data yet</div>
          <div className="empty-state-text">Complete check-in sessions to see trends over time.</div>
        </div>
      </div>
    );
  }

  const chartData = data
    .filter(d => d.cws_score !== null && d.cws_score !== undefined)
    .map(d => ({
      ...d,
      week_number: d.week_number,
      cws_score: Math.round(d.cws_score),
    }));

  return (
    <div className="trend-container">
      <div className="card-header">
        <div>
          <div className="card-title">Cognitive Wellness Score</div>
          <div className="card-subtitle">90-day longitudinal trend</div>
        </div>
        <div className="flex gap-4">
          <div className="flex items-center gap-2">
            <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#34d399' }} />
            <span style={{ fontSize: '12px', color: 'var(--text-tertiary)' }}>Normal</span>
          </div>
          <div className="flex items-center gap-2">
            <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#fbbf24' }} />
            <span style={{ fontSize: '12px', color: 'var(--text-tertiary)' }}>Watch</span>
          </div>
          <div className="flex items-center gap-2">
            <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#f87171' }} />
            <span style={{ fontSize: '12px', color: 'var(--text-tertiary)' }}>Discuss</span>
          </div>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={chartData} margin={{ top: 20, right: 20, bottom: 5, left: 10 }}>
          <defs>
            <linearGradient id="cwsGradient" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#34d399" />
              <stop offset="50%" stopColor="#fbbf24" />
              <stop offset="100%" stopColor="#f87171" />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />

          {/* Color bands */}
          <ReferenceArea y1={90} y2={100} fill="rgba(52, 211, 153, 0.06)" strokeOpacity={0} />
          <ReferenceArea y1={80} y2={90} fill="rgba(251, 191, 36, 0.04)" strokeOpacity={0} />
          <ReferenceArea y1={0} y2={80} fill="rgba(248, 113, 113, 0.04)" strokeOpacity={0} />

          <ReferenceLine y={90} stroke="rgba(52, 211, 153, 0.3)" strokeDasharray="4 4" />
          <ReferenceLine y={80} stroke="rgba(248, 113, 113, 0.3)" strokeDasharray="4 4" />

          <XAxis
            dataKey="week_number"
            stroke="rgba(255,255,255,0.15)"
            tick={{ fontSize: 12, fill: '#64748b' }}
            tickFormatter={(v) => `W${v}`}
            axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
          />
          <YAxis
            domain={[60, 100]}
            stroke="rgba(255,255,255,0.15)"
            tick={{ fontSize: 12, fill: '#64748b' }}
            axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Line
            type="monotone"
            dataKey="cws_score"
            stroke="#6366f1"
            strokeWidth={3}
            dot={(props) => {
              const { cx, cy, payload } = props;
              const color = STATUS_CONFIG[payload.status]?.color || '#6366f1';
              return (
                <circle
                  key={`dot-${payload.week_number}`}
                  cx={cx}
                  cy={cy}
                  r={5}
                  fill={color}
                  stroke="rgba(0,0,0,0.3)"
                  strokeWidth={2}
                />
              );
            }}
            activeDot={{ r: 8, strokeWidth: 3 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
