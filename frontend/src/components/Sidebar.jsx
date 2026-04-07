import { NavLink } from 'react-router-dom';

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="logo">
        <div className="logo-icon">🧠</div>
        <div>
          <div className="logo-text">BrainBridge</div>
          <div className="logo-subtitle">Cognitive Platform</div>
        </div>
      </div>

      <nav>
        <ul className="nav-items">
          <li>
            <NavLink to="/" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`} end>
              <span className="nav-icon">📊</span>
              Dashboard
            </NavLink>
          </li>
          <li>
            <NavLink to="/check-in" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
              <span className="nav-icon">🎙️</span>
              Start Check-In
            </NavLink>
          </li>
          <li>
            <NavLink to="/trends" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
              <span className="nav-icon">📈</span>
              Trends
            </NavLink>
          </li>
          <li>
            <NavLink to="/history" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
              <span className="nav-icon">📋</span>
              Session History
            </NavLink>
          </li>
        </ul>

        <div className="nav-section-title">Reports</div>
        <ul className="nav-items">
          <li>
            <NavLink to="/report" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
              <span className="nav-icon">📄</span>
              Brain Health Summary
            </NavLink>
          </li>
        </ul>

        <div className="nav-section-title">Settings</div>
        <ul className="nav-items">
          <li>
            <NavLink to="/settings" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
              <span className="nav-icon">⚙️</span>
              Privacy & Settings
            </NavLink>
          </li>
        </ul>
      </nav>

      <div style={{ marginTop: 'auto', paddingTop: 'var(--space-6)', borderTop: '1px solid var(--border-subtle)' }}>
        <div className="nav-item" style={{ cursor: 'default' }}>
          <span className="nav-icon">👤</span>
          <div>
            <div style={{ fontSize: 'var(--font-sm)', fontWeight: 600 }}>Linda Morrison</div>
            <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)' }}>Caregiver</div>
          </div>
        </div>
      </div>
    </aside>
  );
}
