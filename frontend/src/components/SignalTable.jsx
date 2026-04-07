import { FEATURES } from '../utils/constants';

export default function SignalTable({ features, showDelta = true }) {
  if (!features || features.length === 0) return null;

  return (
    <table className="signal-table">
      <thead>
        <tr>
          <th>Signal</th>
          <th>Domain</th>
          <th>Value</th>
          {showDelta && <th>Change</th>}
          {showDelta && <th>Z-Score</th>}
        </tr>
      </thead>
      <tbody>
        {features.map(f => {
          const meta = FEATURES[f.feature_name] || {};
          const deltaClass = f.percentile_change > 5 ? 'delta-positive'
            : f.percentile_change < -5 ? 'delta-negative'
            : 'delta-neutral';

          // Some features increasing is bad (pauses, pronoun ratio), some decreasing is bad (speech rate, vocabulary)
          const badIncrease = ['pause_before_nouns', 'mean_pause_duration', 'filled_pause_rate', 'pronoun_noun_ratio'];
          const isBad = badIncrease.includes(f.feature_name)
            ? f.percentile_change > 10
            : f.percentile_change < -10;

          return (
            <tr key={f.feature_name} style={isBad ? { background: 'rgba(248, 113, 113, 0.05)' } : {}}>
              <td>
                <div className="signal-name">{meta.icon} {meta.label || f.feature_name}</div>
              </td>
              <td>
                <div className="signal-domain">{meta.domain || '—'}</div>
              </td>
              <td>{f.value?.toFixed(2)} <span style={{ color: 'var(--text-muted)', fontSize: '11px' }}>{meta.unit}</span></td>
              {showDelta && (
                <td className={deltaClass}>
                  {f.percentile_change != null ? `${f.percentile_change > 0 ? '+' : ''}${f.percentile_change.toFixed(1)}%` : '—'}
                </td>
              )}
              {showDelta && (
                <td style={{ color: Math.abs(f.z_score) > 1.5 ? 'var(--status-discuss)' : 'var(--text-tertiary)' }}>
                  {f.z_score != null ? f.z_score.toFixed(2) : '—'}
                </td>
              )}
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
