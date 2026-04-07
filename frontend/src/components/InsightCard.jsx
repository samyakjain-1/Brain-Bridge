import { useState, useEffect } from 'react';

export default function InsightCard({ insight, animate = true }) {
  const [visible, setVisible] = useState(!animate);

  useEffect(() => {
    if (animate) {
      const timer = setTimeout(() => setVisible(true), 300);
      return () => clearTimeout(timer);
    }
  }, [animate]);

  if (!insight) return null;

  const status = insight.status || 'normal';

  return (
    <div className={`insight-card ${status}`} id="insight-card">
      <div className="flex items-center gap-3 mb-6">
        <span className={`status-badge ${status}`}>
          <span className="status-dot" />
          {status === 'normal' ? 'At Baseline' : status === 'watch' ? 'Watch' : 'Discuss with Doctor'}
        </span>
        {insight.cws_score && (
          <span style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)' }}>
            CWS: {Math.round(insight.cws_score)}
          </span>
        )}
      </div>

      <h2 className="insight-headline">{insight.headline}</h2>

      <div className={`insight-section ${visible ? 'animate-in' : ''}`} style={{ animationDelay: '0.1s' }}>
        <div className="insight-label">What Changed</div>
        <div className="insight-value">{insight.what_changed}</div>
      </div>

      <div className={`insight-section ${visible ? 'animate-in' : ''}`} style={{ animationDelay: '0.3s' }}>
        <div className="insight-label">Over</div>
        <div className="insight-value">{insight.over_window}</div>
      </div>

      <div className={`insight-section ${visible ? 'animate-in' : ''}`} style={{ animationDelay: '0.5s' }}>
        <div className="insight-label">Why It Matters</div>
        <div className="insight-value">{insight.why_matters}</div>
      </div>

      <div className={`insight-section ${visible ? 'animate-in' : ''}`} style={{ animationDelay: '0.7s' }}>
        <div className="insight-label">Next Step</div>
        <div className="insight-value" style={{ fontWeight: 500, color: 'var(--text-primary)' }}>
          {insight.next_step}
        </div>
      </div>

      {insight.signals_flagged && insight.signals_flagged.length > 0 && (
        <div className={`insight-section ${visible ? 'animate-in' : ''}`} style={{ animationDelay: '0.9s', marginTop: 'var(--space-6)' }}>
          <div className="insight-label">Signals Involved</div>
          <div className="flex gap-2" style={{ flexWrap: 'wrap', marginTop: 'var(--space-2)' }}>
            {insight.signals_flagged.map(signal => (
              <span key={signal} className="tag">
                {signal.replace(/_/g, ' ')}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
