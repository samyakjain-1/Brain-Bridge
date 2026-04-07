export default function SettingsPage() {
  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">⚙️ Privacy & Settings</h1>
        <p className="page-subtitle">Manage your data and preferences</p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)', maxWidth: '600px' }}>
        <div className="card">
          <div className="card-title" style={{ marginBottom: 'var(--space-4)' }}>🔒 Privacy</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
            <div className="flex justify-between items-center">
              <div>
                <div style={{ fontWeight: 500 }}>On-device processing</div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>All audio is processed on this device</div>
              </div>
              <span className="status-badge normal">Active</span>
            </div>
            <div className="flex justify-between items-center">
              <div>
                <div style={{ fontWeight: 500 }}>Research contribution</div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>Anonymized data for research</div>
              </div>
              <span className="status-badge" style={{ color: 'var(--text-muted)', background: 'var(--bg-glass)', border: '1px solid var(--border-subtle)' }}>Off</span>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-title" style={{ marginBottom: 'var(--space-4)' }}>📱 Notifications</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
            <div className="flex justify-between items-center">
              <div>
                <div style={{ fontWeight: 500 }}>Weekly check-in reminder</div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>Sunday at 10:00 AM</div>
              </div>
              <span className="status-badge normal">On</span>
            </div>
            <div className="flex justify-between items-center">
              <div>
                <div style={{ fontWeight: 500 }}>Insight notifications</div>
                <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>Notify when status changes</div>
              </div>
              <span className="status-badge normal">On</span>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-title" style={{ marginBottom: 'var(--space-4)', color: 'var(--status-discuss)' }}>⚠️ Data Management</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
            <button className="btn btn-secondary">Delete individual sessions</button>
            <button className="btn btn-secondary" style={{ borderColor: 'var(--status-discuss-border)', color: 'var(--status-discuss)' }}>Delete all data</button>
          </div>
        </div>
      </div>
    </div>
  );
}
