import { useState, useEffect } from 'react';
import api from '../utils/api';
import TrendChart from '../components/TrendChart';
import SignalTable from '../components/SignalTable';
import InsightCard from '../components/InsightCard';
import StatusBadge from '../components/StatusBadge';

export default function TrendsPage() {
  const [trends, setTrends] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [selectedSession, setSelectedSession] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    try {
      const persons = await api.getPersons();
      if (persons.length > 0) {
        const [trendData, sessionData] = await Promise.all([
          api.getTrends(persons[0].id),
          api.getSessions(persons[0].id),
        ]);
        setTrends(trendData);
        setSessions(sessionData);

        // Select the latest session with an insight
        const latest = sessionData.find(s => s.insight);
        if (latest) setSelectedSession(latest);
      }
    } catch (err) {
      console.error('Failed to load trends:', err);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="processing-container">
        <div className="processing-spinner" />
        <div style={{ color: 'var(--text-secondary)' }}>Loading trends...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">📈 Cognitive Trends</h1>
        <p className="page-subtitle">{trends?.person_name}'s longitudinal speech pattern analysis</p>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <button className={`tab ${activeTab === 'overview' ? 'active' : ''}`} onClick={() => setActiveTab('overview')}>
          Overview
        </button>
        <button className={`tab ${activeTab === 'signals' ? 'active' : ''}`} onClick={() => setActiveTab('signals')}>
          Signal Details
        </button>
        <button className={`tab ${activeTab === 'comparison' ? 'active' : ''}`} onClick={() => setActiveTab('comparison')}>
          Comparison
        </button>
      </div>

      {activeTab === 'overview' && (
        <>
          <TrendChart data={trends?.data_points || []} height={350} />

          {selectedSession?.insight && (
            <div className="mt-8">
              <h2 style={{ fontSize: 'var(--font-lg)', fontWeight: 600, marginBottom: 'var(--space-4)' }}>
                Latest Insight — Week {selectedSession.week_number}
              </h2>
              <InsightCard insight={selectedSession.insight} animate={false} />
            </div>
          )}
        </>
      )}

      {activeTab === 'signals' && (
        <div>
          {selectedSession?.features && selectedSession.features.length > 0 ? (
            <div className="card">
              <div className="card-header">
                <div>
                  <div className="card-title">12 Signal Breakdown</div>
                  <div className="card-subtitle">Week {selectedSession.week_number} — Latest session</div>
                </div>
                <StatusBadge status={selectedSession.insight?.status} />
              </div>
              <SignalTable features={selectedSession.features} />
            </div>
          ) : (
            <div className="card">
              <div className="card-header">
                <div className="card-title">12 Signal Breakdown</div>
              </div>

              {/* Show signal info even without live data */}
              <div style={{ padding: 'var(--space-4)' }}>
                <p style={{ color: 'var(--text-secondary)', marginBottom: 'var(--space-4)' }}>
                  Signal details for the latest session. Each signal is compared against {trends?.person_name}'s personal baseline.
                </p>
                <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))' }}>
                  {[
                    { name: 'Pause Before Nouns', change: '+41%', status: 'discuss', domain: 'Semantic Memory' },
                    { name: 'Vocabulary Richness', change: '-12%', status: 'discuss', domain: 'Semantic Memory' },
                    { name: 'Mean Pause Duration', change: '+28%', status: 'watch', domain: 'Processing Latency' },
                    { name: 'Filled Pause Rate', change: '+18%', status: 'watch', domain: 'Executive Function' },
                    { name: 'Speech Rate', change: '-18%', status: 'watch', domain: 'Processing Speed' },
                    { name: 'Sentence Length', change: '-15%', status: 'watch', domain: 'Syntactic Processing' },
                    { name: 'Pronoun-to-Noun', change: '+12%', status: 'normal', domain: 'Semantic Memory' },
                    { name: 'Pitch Variability', change: '-8%', status: 'normal', domain: 'Affective Processing' },
                    { name: 'Articulation Rate', change: '-10%', status: 'normal', domain: 'Motor Speech' },
                    { name: 'Intensity Variability', change: '-6%', status: 'normal', domain: 'Engagement' },
                    { name: 'Phonation Ratio', change: '-2%', status: 'normal', domain: 'Motor/Respiratory' },
                    { name: 'Spectral Centroid', change: '-5%', status: 'normal', domain: 'Vocal Quality' },
                  ].map(signal => (
                    <div key={signal.name} className="stat-card" style={
                      signal.status === 'discuss' ? { borderColor: 'var(--status-discuss-border)', background: 'var(--status-discuss-bg)' } :
                      signal.status === 'watch' ? { borderColor: 'var(--status-watch-border)', background: 'var(--status-watch-bg)' } : {}
                    }>
                      <div style={{ fontSize: 'var(--font-sm)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '2px' }}>
                        {signal.name}
                      </div>
                      <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', marginBottom: 'var(--space-2)' }}>
                        {signal.domain}
                      </div>
                      <div style={{
                        fontSize: 'var(--font-2xl)',
                        fontWeight: 700,
                        color: signal.status === 'discuss' ? 'var(--status-discuss)' :
                               signal.status === 'watch' ? 'var(--status-watch)' : 'var(--text-secondary)',
                      }}>
                        {signal.change}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'comparison' && (
        <div>
          <h2 style={{ fontSize: 'var(--font-lg)', fontWeight: 600, marginBottom: 'var(--space-6)' }}>
            Side-by-Side: 6 Weeks Ago vs. Today
          </h2>
          <div className="comparison-grid">
            <div>
              <div className="comparison-label">6 Weeks Ago (Week 8)</div>
              <div className="insight-card normal">
                <div className="flex items-center gap-3 mb-6">
                  <StatusBadge status="normal" />
                  <span style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)' }}>CWS: 98</span>
                </div>
                <h2 className="insight-headline" style={{ color: 'var(--status-normal)' }}>
                  {trends?.person_name || 'Margaret'} is speaking at her personal baseline.
                </h2>
                <div className="insight-section">
                  <div className="insight-label">What Changed</div>
                  <div className="insight-value">All 12 signals are within {trends?.person_name || 'Margaret'}'s normal range.</div>
                </div>
                <div className="insight-section">
                  <div className="insight-label">Over</div>
                  <div className="insight-value">This week's session is consistent with her last 8 sessions.</div>
                </div>
                <div className="insight-section">
                  <div className="insight-label">Why It Matters</div>
                  <div className="insight-value">Stable patterns across multiple signals are a meaningful sign of cognitive consistency. No change is detected.</div>
                </div>
                <div className="insight-section">
                  <div className="insight-label">Next Step</div>
                  <div className="insight-value" style={{ fontWeight: 500, color: 'var(--text-primary)' }}>No action needed. Continue weekly check-ins as usual.</div>
                </div>
              </div>
            </div>

            <div>
              <div className="comparison-label" style={{ color: 'var(--status-discuss)' }}>Today (Week 14)</div>
              <div className="insight-card discuss">
                <div className="flex items-center gap-3 mb-6">
                  <StatusBadge status="discuss" />
                  <span style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)' }}>CWS: 76</span>
                </div>
                <h2 className="insight-headline" style={{ color: 'var(--status-discuss)' }}>
                  Something has shifted. Here is what BrainBridge noticed.
                </h2>
                <div className="insight-section">
                  <div className="insight-label">What Changed</div>
                  <div className="insight-value">Pause duration before key words increased 41% above {trends?.person_name || 'Margaret'}'s baseline.</div>
                </div>
                <div className="insight-section">
                  <div className="insight-label">Over</div>
                  <div className="insight-value">The last 3 weeks — present in 4 of the last 5 sessions.</div>
                </div>
                <div className="insight-section">
                  <div className="insight-label">Why It Matters</div>
                  <div className="insight-value">Word retrieval difficulty often surfaces as longer pauses before nouns and names. Patterns consistent across sessions carry more weight than any single change.</div>
                </div>
                <div className="insight-section">
                  <div className="insight-label">Next Step</div>
                  <div className="insight-value" style={{ fontWeight: 500, color: 'var(--text-primary)' }}>Worth a conversation with {trends?.person_name || 'Margaret'}'s doctor at the next visit.</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
