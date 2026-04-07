import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';
import StatusBadge from '../components/StatusBadge';
import { formatDate } from '../utils/constants';

export default function HistoryPage() {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedSession, setSelectedSession] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    loadSessions();
  }, []);

  async function loadSessions() {
    try {
      const persons = await api.getPersons();
      if (persons.length > 0) {
        const data = await api.getSessions(persons[0].id);
        setSessions(data);
      }
    } catch (err) {
      console.error('Failed to load sessions:', err);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="processing-container">
        <div className="processing-spinner" />
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">📋 Session History</h1>
        <p className="page-subtitle">{sessions.length} sessions recorded</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: selectedSession ? '1fr 1fr' : '1fr', gap: 'var(--space-6)' }}>
        <div className="session-list" style={{ maxHeight: '70vh', overflowY: 'auto' }}>
          {sessions.map(s => (
            <div
              key={s.id}
              className="session-item"
              onClick={() => setSelectedSession(s)}
              style={selectedSession?.id === s.id ? {
                borderColor: 'var(--accent-primary)',
                background: 'var(--accent-primary-glow)',
              } : {}}
              id={`history-session-${s.id}`}
            >
              <div className="session-week">Wk {s.week_number}</div>
              <div className="session-info">
                <div className="session-prompt">{s.prompt_text || `Session #${s.id}`}</div>
                <div className="session-date">
                  {formatDate(s.recorded_at)}
                  {s.duration && <span> · {Math.round(s.duration)}s</span>}
                </div>
              </div>
              {s.insight && <StatusBadge status={s.insight.status} />}
            </div>
          ))}
        </div>

        {selectedSession && (
          <div className="card" style={{ position: 'sticky', top: 'var(--space-8)', height: 'fit-content' }}>
            <div className="card-header">
              <div>
                <div className="card-title">Session Detail</div>
                <div className="card-subtitle">Week {selectedSession.week_number} · {formatDate(selectedSession.recorded_at)}</div>
              </div>
              {selectedSession.insight && <StatusBadge status={selectedSession.insight.status} />}
            </div>

            {selectedSession.prompt_text && (
              <div style={{ marginBottom: 'var(--space-5)' }}>
                <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 'var(--space-2)' }}>
                  Prompt
                </div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)', fontStyle: 'italic' }}>
                  "{selectedSession.prompt_text}"
                </div>
              </div>
            )}

            {selectedSession.transcript && (
              <div style={{ marginBottom: 'var(--space-5)' }}>
                <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 'var(--space-2)' }}>
                  Transcript
                </div>
                <div style={{
                  fontSize: 'var(--font-sm)',
                  color: 'var(--text-secondary)',
                  background: 'var(--bg-glass)',
                  padding: 'var(--space-4)',
                  borderRadius: 'var(--radius-md)',
                  lineHeight: 1.7,
                  maxHeight: '200px',
                  overflowY: 'auto',
                }}>
                  "{selectedSession.transcript}"
                </div>
              </div>
            )}

            {selectedSession.notes && (
              <div style={{ marginBottom: 'var(--space-5)' }}>
                <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 'var(--space-2)' }}>
                  Notes
                </div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>
                  {selectedSession.notes}
                </div>
              </div>
            )}

            {selectedSession.context_tags?.length > 0 && (
              <div style={{ marginBottom: 'var(--space-5)' }}>
                <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 'var(--space-2)' }}>
                  Context Tags
                </div>
                <div className="flex gap-2">
                  {selectedSession.context_tags.map(tag => (
                    <span key={tag} className="tag">{tag}</span>
                  ))}
                </div>
              </div>
            )}

            {selectedSession.insight && (
              <div>
                <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 'var(--space-2)' }}>
                  Insight
                </div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>
                  {selectedSession.insight.headline}
                </div>
                {selectedSession.insight.cws_score && (
                  <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)', marginTop: 'var(--space-1)' }}>
                    CWS: {Math.round(selectedSession.insight.cws_score)}
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
