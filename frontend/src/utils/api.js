const API_BASE = 'http://localhost:8000/api';

async function fetchJSON(url, options = {}) {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export const api = {
  // Persons
  getPersons: () => fetchJSON('/persons/'),
  getPerson: (id) => fetchJSON(`/persons/${id}`),
  createPerson: (data) => fetchJSON('/persons/', { method: 'POST', body: JSON.stringify(data) }),

  // Sessions
  getSessions: (personId) => fetchJSON(`/sessions/person/${personId}`),
  getSession: (id) => fetchJSON(`/sessions/${id}`),
  createSession: (data) => fetchJSON('/sessions/', { method: 'POST', body: JSON.stringify(data) }),
  analyzeSession: (data) => fetchJSON('/sessions/analyze', { method: 'POST', body: JSON.stringify(data) }),
  getPrompts: (personId) => fetchJSON(`/sessions/prompts/${personId}`),

  // Trends
  getTrends: (personId) => fetchJSON(`/trends/${personId}`),
  getFeatureTrends: (personId, featureName) =>
    fetchJSON(`/trends/${personId}/features${featureName ? `?feature_name=${featureName}` : ''}`),

  // Reports
  generateReport: (personId) => fetchJSON(`/reports/${personId}/generate`, { method: 'POST' }),
  getReports: (personId) => fetchJSON(`/reports/${personId}`),

  // Health
  healthCheck: () => fetchJSON('/health'),
};

export default api;
