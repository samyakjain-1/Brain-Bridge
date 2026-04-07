import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';
import StatusBadge from '../components/StatusBadge';
import TrendChart from '../components/TrendChart';
import InsightCard from '../components/InsightCard';
import { formatDate } from '../utils/constants';

export default function DashboardPage() {
  const [person, setPerson] = useState(null);
  const [trends, setTrends] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [latestInsight, setLatestInsight] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    try {
      const persons = await api.getPersons();
      if (persons.length === 0) {
        navigate('/onboarding');
        return;
      }

      const p = persons[0];
      setPerson(p);

      const [trendData, sessionData] = await Promise.all([
        api.getTrends(p.id),
        api.getSessions(p.id),
      ]);

      setTrends(trendData);
      setSessions(sessionData);

      // Get latest insight from most recent session
      if (sessionData.length > 0 && sessionData[0].insight) {
        setLatestInsight(sessionData[0].insight);
      }
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="processing-container">
        <div className="processing-spinner" />
        <div style={{ color: 'var(--text-secondary)' }}>Loading dashboard...</div>
      </div>
    );
  }

  if (!person) return null;

  const latestCWS = trends?.data_points?.filter(d => d.cws_score).slice(-1)[0];
  const totalSessions = sessions.length;
  const weeksActive = trends?.data_points ? Math.max(...trends.data_points.map(d => d.week_number || 0)) : 0;

  return (
    <div>
      {/* Person Header */}
      <div className="person-header">
        <div className="person-avatar">{person.name[0]}</div>
        <div className="person-meta">
          <h1 className="person-name">{person.name}</h1>
          <div className="person-detail">
            Age {person.age} · Monitored by Linda · {totalSessions} sessions
          </div>
        </div>
        <button className="btn btn-primary btn-large" onClick={() => navigate('/check-in')} id="start-checkin-btn">
          🎙️ Start Sunday Check-In
        </button>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid mb-8">
        <div className="stat-card">
          <div className={`stat-value ${latestCWS?.status || 'normal'}`} style={{ color: latestCWS?.status === 'discuss' ? 'var(--status-discuss)' : latestCWS?.status === 'watch' ? 'var(--status-watch)' : 'var(--status-normal)' }}>
            {latestCWS?.cws_score ? Math.round(latestCWS.cws_score) : '—'}
          </div>
          <div className="stat-label">Current CWS</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--text-primary)' }}>{totalSessions}</div>
          <div className="stat-label">Total Sessions</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--text-primary)' }}>{weeksActive}</div>
          <div className="stat-label">Weeks Active</div>
        </div>
        <div className="stat-card">
          <div style={{ marginBottom: 'var(--space-1)' }}>
            <StatusBadge status={latestCWS?.status || 'normal'} />
          </div>
          <div className="stat-label">Current Status</div>
        </div>
      </div>

      {/* Latest Insight */}
      {latestInsight && (
        <div className="mb-8">
          <h2 style={{ fontSize: 'var(--font-lg)', fontWeight: 600, marginBottom: 'var(--space-4)' }}>
            Latest Insight
          </h2>
          <InsightCard insight={latestInsight} animate={false} />
        </div>
      )}

      {/* Trend Chart */}
      <div className="mb-8">
        <TrendChart data={trends?.data_points || []} />
      </div>

      {/* Recent Sessions */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">Recent Sessions</div>
          <button className="btn btn-secondary" onClick={() => navigate('/history')}>View All</button>
        </div>
        <div className="session-list">
          {sessions.slice(0, 5).map(s => (
            <div
              key={s.id}
              className="session-item"
              onClick={() => navigate(`/session/${s.id}`)}
              id={`session-${s.id}`}
            >
              <div className="session-week">Wk {s.week_number}</div>
              <div className="session-info">
                <div className="session-prompt">{s.prompt_text || 'Session'}</div>
                <div className="session-date">{formatDate(s.recorded_at)}</div>
              </div>
              {s.insight && <StatusBadge status={s.insight.status} />}
              {s.context_tags?.length > 0 && (
                <div className="flex gap-2">
                  {s.context_tags.map(tag => (
                    <span key={tag} className="tag">{tag}</span>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
