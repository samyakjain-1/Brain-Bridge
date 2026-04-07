import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';

export default function OnboardingPage() {
  const [step, setStep] = useState(0);
  const [name, setName] = useState('');
  const [age, setAge] = useState('');
  const [relationship, setRelationship] = useState('');
  const [consent, setConsent] = useState(false);
  const navigate = useNavigate();

  async function handleComplete() {
    try {
      await api.createPerson({ name, age: parseInt(age) || null, relationship_to_user: relationship });
      navigate('/');
    } catch (err) {
      console.error(err);
      navigate('/');
    }
  }

  const steps = [
    // Welcome
    <div key="0" className="onboarding-step">
      <div className="onboarding-title">Welcome to BrainBridge</div>
      <p className="onboarding-text">
        A gentle way to observe cognitive changes over time — through the conversations you're already having.
      </p>
      <p className="onboarding-text" style={{ fontSize: 'var(--font-base)', color: 'var(--text-tertiary)' }}>
        BrainBridge listens to 12 patterns in natural speech and compares them against a personal baseline
        built over time. Not a test. Not a score. A mirror.
      </p>
      <button className="btn btn-primary btn-large" onClick={() => setStep(1)} id="get-started-btn">
        Get Started →
      </button>
    </div>,

    // Person setup
    <div key="1" className="onboarding-step">
      <div className="onboarding-title">Who will you be checking in with?</div>
      <p className="onboarding-text">Tell us about the person you'd like to monitor.</p>

      <div className="form-group">
        <label className="form-label">Their first name</label>
        <input className="form-input" placeholder="e.g., Margaret" value={name} onChange={e => setName(e.target.value)} id="person-name-input" />
      </div>
      <div className="form-group">
        <label className="form-label">Their age</label>
        <input className="form-input" type="number" placeholder="e.g., 74" value={age} onChange={e => setAge(e.target.value)} id="person-age-input" />
      </div>
      <div className="form-group">
        <label className="form-label">Your relationship</label>
        <input className="form-input" placeholder="e.g., mother, father, spouse" value={relationship} onChange={e => setRelationship(e.target.value)} id="relationship-input" />
      </div>

      <div className="flex gap-4 mt-6">
        <button className="btn btn-secondary" onClick={() => setStep(0)}>← Back</button>
        <button className="btn btn-primary btn-large" onClick={() => setStep(2)} disabled={!name} id="continue-btn">
          Continue →
        </button>
      </div>
    </div>,

    // Consent
    <div key="2" className="onboarding-step">
      <div className="onboarding-title">Privacy & Consent</div>
      <p className="onboarding-text">BrainBridge is built with privacy at its core.</p>

      <div className="card" style={{ marginBottom: 'var(--space-6)' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
          <div className="flex items-center gap-3">
            <span style={{ fontSize: '24px' }}>🔒</span>
            <div>
              <div style={{ fontWeight: 600 }}>On-device processing</div>
              <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>Audio is analyzed on this device. No recordings are uploaded.</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span style={{ fontSize: '24px' }}>🗑️</span>
            <div>
              <div style={{ fontWeight: 600 }}>Delete anytime</div>
              <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>Remove any session or your entire account at any time.</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span style={{ fontSize: '24px' }}>📊</span>
            <div>
              <div style={{ fontWeight: 600 }}>No diagnosis</div>
              <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>BrainBridge observes patterns. It does not diagnose or replace doctors.</div>
            </div>
          </div>
        </div>
      </div>

      <label className="flex items-center gap-3" style={{ cursor: 'pointer', marginBottom: 'var(--space-6)' }}>
        <input type="checkbox" checked={consent} onChange={e => setConsent(e.target.checked)} style={{ width: 20, height: 20, accentColor: 'var(--accent-primary)' }} id="consent-checkbox" />
        <span style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)' }}>
          I consent to recording speech during check-in sessions for on-device analysis. I understand this is an observational tool, not a diagnostic one.
        </span>
      </label>

      <div className="flex gap-4">
        <button className="btn btn-secondary" onClick={() => setStep(1)}>← Back</button>
        <button className="btn btn-primary btn-large" onClick={handleComplete} disabled={!consent} id="complete-setup-btn">
          ✓ Complete Setup
        </button>
      </div>
    </div>,
  ];

  return (
    <div className="onboarding-container">
      {/* Progress */}
      <div className="flex gap-2 mb-8">
        {[0, 1, 2].map(i => (
          <div key={i} style={{
            flex: 1, height: 3, borderRadius: 2,
            background: i <= step ? 'var(--accent-primary)' : 'var(--border-subtle)',
            transition: 'all var(--transition-base)',
          }} />
        ))}
      </div>
      {steps[step]}
    </div>
  );
}
