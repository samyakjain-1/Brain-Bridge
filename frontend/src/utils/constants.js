/**
 * Feature definitions mapping signal names to display labels,
 * domains, and clinical correlates.
 */
export const FEATURES = {
  speech_rate: { label: 'Speech Rate', unit: 'syl/sec', domain: 'Processing Speed', icon: '⚡' },
  mean_pause_duration: { label: 'Mean Pause Duration', unit: 'sec', domain: 'Processing Latency', icon: '⏸️' },
  pause_before_nouns: { label: 'Pause Before Nouns', unit: 'sec', domain: 'Semantic Memory', icon: '🔤' },
  filled_pause_rate: { label: 'Filled Pause Rate', unit: 'rate', domain: 'Executive Function', icon: '💭' },
  phonation_ratio: { label: 'Phonation Ratio', unit: 'ratio', domain: 'Motor / Respiratory', icon: '🫁' },
  f0_variability: { label: 'Pitch Variability', unit: 'Hz', domain: 'Affective Processing', icon: '🎵' },
  articulation_rate: { label: 'Articulation Rate', unit: 'syl/sec', domain: 'Motor Speech', icon: '🗣️' },
  spectral_centroid_trend: { label: 'Spectral Centroid', unit: 'slope', domain: 'Vocal Quality', icon: '📊' },
  intensity_variability: { label: 'Intensity Variability', unit: 'dB', domain: 'Engagement', icon: '📢' },
  vocabulary_richness: { label: 'Vocabulary Richness', unit: 'TTR', domain: 'Semantic Memory', icon: '📖' },
  mean_sentence_length: { label: 'Sentence Length', unit: 'words', domain: 'Syntactic Processing', icon: '📝' },
  pronoun_noun_ratio: { label: 'Pronoun-to-Noun Ratio', unit: 'ratio', domain: 'Semantic Memory', icon: '🔄' },
};

export const STATUS_CONFIG = {
  normal: {
    label: 'Normal',
    color: '#34d399',
    bgColor: 'rgba(52, 211, 153, 0.12)',
    borderColor: 'rgba(52, 211, 153, 0.25)',
    description: 'All signals within personal baseline',
  },
  watch: {
    label: 'Watch',
    color: '#fbbf24',
    bgColor: 'rgba(251, 191, 36, 0.12)',
    borderColor: 'rgba(251, 191, 36, 0.25)',
    description: 'A pattern has shifted — monitoring',
  },
  discuss: {
    label: 'Discuss',
    color: '#f87171',
    bgColor: 'rgba(248, 113, 113, 0.12)',
    borderColor: 'rgba(248, 113, 113, 0.25)',
    description: 'Consistent pattern — discuss with doctor',
  },
};

export function formatDate(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

export function formatTime(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
}

export function getStatusClass(status) {
  return status || 'normal';
}
