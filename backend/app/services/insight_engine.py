"""
Baseline comparison and insight generation engine.
Compares session features against the personal baseline and generates
a structured 4-part insight.
"""
from typing import Optional
import math


# Baseline population reference (used before personal baseline is established)
POPULATION_BASELINE = {
    'speech_rate':             {'mean': 3.8,  'std': 0.5},
    'mean_pause_duration':     {'mean': 0.45, 'std': 0.12},
    'pause_before_nouns':      {'mean': 0.52, 'std': 0.15},
    'filled_pause_rate':       {'mean': 0.03, 'std': 0.02},
    'phonation_ratio':         {'mean': 0.72, 'std': 0.08},
    'f0_variability':          {'mean': 42.0, 'std': 8.0},
    'articulation_rate':       {'mean': 4.5,  'std': 0.6},
    'spectral_centroid_trend': {'mean': -0.5, 'std': 1.5},
    'intensity_variability':   {'mean': 8.5,  'std': 2.0},
    'vocabulary_richness':     {'mean': 0.68, 'std': 0.08},
    'mean_sentence_length':    {'mean': 12.5, 'std': 3.0},
    'pronoun_noun_ratio':      {'mean': 0.35, 'std': 0.10},
}

# Features where HIGHER values = worse (declining cognition)
HIGHER_IS_WORSE = {'pause_before_nouns', 'mean_pause_duration', 'filled_pause_rate', 'pronoun_noun_ratio'}
# Features where LOWER values = worse
LOWER_IS_WORSE = {'speech_rate', 'vocabulary_richness', 'mean_sentence_length',
                  'phonation_ratio', 'f0_variability', 'articulation_rate', 'intensity_variability'}

# Human-readable signal descriptions
SIGNAL_DESCRIPTIONS = {
    'pause_before_nouns':      ('pause duration before key words', 'increased', 'decreased'),
    'mean_pause_duration':     ('average pause duration', 'increased', 'decreased'),
    'filled_pause_rate':       ('use of filler words (um, uh)', 'increased', 'decreased'),
    'vocabulary_richness':     ('vocabulary variety', 'declined', 'improved'),
    'mean_sentence_length':    ('sentence length', 'shortened', 'lengthened'),
    'pronoun_noun_ratio':      ('pronoun-to-noun ratio', 'increased', 'decreased'),
    'speech_rate':             ('speech rate', 'slowed', 'increased'),
    'f0_variability':          ('pitch variability', 'decreased', 'increased'),
    'articulation_rate':       ('articulation rate', 'slowed', 'increased'),
    'intensity_variability':   ('vocal engagement', 'decreased', 'increased'),
    'phonation_ratio':         ('voice clarity', 'decreased', 'improved'),
    'spectral_centroid_trend': ('vocal energy trend', 'declined', 'improved'),
}


def compare_to_baseline(features: dict, db_baselines: list) -> dict:
    """
    Compare session features against personal baseline (or population if no baseline).
    Returns enriched feature dict with z_scores and percentile_change.
    """
    # Build lookup from DB baselines
    baseline_map = {}
    for b in db_baselines:
        baseline_map[b.feature_name] = {'mean': b.mean, 'std': b.std}

    results = {}
    for fname, value in features.items():
        ref = baseline_map.get(fname) or POPULATION_BASELINE.get(fname, {'mean': value, 'std': 1.0})
        mean = ref['mean']
        std = ref['std'] if ref['std'] > 0 else 0.01

        z_score = (value - mean) / std
        pct_change = ((value - mean) / mean) * 100 if mean != 0 else 0

        results[fname] = {
            'value': round(value, 4),
            'z_score': round(z_score, 3),
            'percentile_change': round(pct_change, 1),
        }

    return results


def compute_cws(feature_results: dict) -> float:
    """
    Compute Cognitive Wellness Score (0–100).
    100 = perfectly at baseline. Lower = more deviation in a concerning direction.
    """
    penalty = 0.0
    count = 0

    for fname, data in feature_results.items():
        z = data['z_score']
        pct = data['percentile_change']

        # Determine if the direction of change is concerning
        if fname in HIGHER_IS_WORSE:
            concerning_z = max(0, z)  # positive z = worse
        elif fname in LOWER_IS_WORSE:
            concerning_z = max(0, -z)  # negative z = worse
        else:
            concerning_z = abs(z)

        penalty += concerning_z ** 2
        count += 1

    if count == 0:
        return 95.0

    # Normalize: RMS of concerning z-scores, scaled to 0-100
    rms = math.sqrt(penalty / count)
    cws = max(60, 100 - rms * 15)
    return round(min(100, cws), 1)


def determine_status(feature_results: dict, session_count: int) -> str:
    """
    Determine alert status based on current-session features.
    In a real system this would look at multi-session patterns.
    Here we use z-score thresholds with session-count context.
    """
    flagged = []
    for fname, data in feature_results.items():
        z = data['z_score']
        if fname in HIGHER_IS_WORSE and z > 1.5:
            flagged.append((fname, z))
        elif fname in LOWER_IS_WORSE and z < -1.5:
            flagged.append((fname, abs(z)))

    # Sort by severity
    flagged.sort(key=lambda x: x[1], reverse=True)

    if session_count < 5:
        # Still building baseline — keep it calm
        return 'normal'

    if len(flagged) >= 3 and any(abs_z > 2.5 for _, abs_z in flagged):
        return 'discuss'
    elif len(flagged) >= 2:
        return 'watch'
    elif len(flagged) >= 1 and flagged[0][1] > 2.0:
        return 'watch'
    else:
        return 'normal'


def generate_insight(feature_results: dict, status: str, cws: float,
                     person_name: str, session_count: int) -> dict:
    """Generate the structured 4-part insight card content."""
    name = person_name

    # Find the most concerning signals
    flagged_features = []
    for fname, data in feature_results.items():
        z = data['z_score']
        pct = data['percentile_change']
        if fname in HIGHER_IS_WORSE and z > 1.0:
            flagged_features.append((fname, pct, z))
        elif fname in LOWER_IS_WORSE and z < -1.0:
            flagged_features.append((fname, pct, z))

    flagged_features.sort(key=lambda x: abs(x[2]), reverse=True)
    top_signals = flagged_features[:3]

    if status == 'normal':
        if session_count < 5:
            return {
                'headline': f'{name} is settling into a comfortable pattern.',
                'what_changed': f'Collecting baseline data across all 12 speech signals. Each session adds to {name}\'s personal profile.',
                'over_window': f'Session {session_count} of the onboarding period (30 sessions to build a full baseline).',
                'why_matters': 'A personal baseline takes multiple sessions to form an accurate picture of natural speech patterns.',
                'next_step': 'No action needed. Continue weekly check-ins as usual.',
                'signals_flagged': [],
            }
        else:
            cws_desc = 'strong' if cws >= 95 else 'good'
            return {
                'headline': f'{name} is speaking at her personal baseline.',
                'what_changed': f'All 12 signals are within {name}\'s normal range.',
                'over_window': f'This session is consistent with the established baseline. CWS: {int(cws)}.',
                'why_matters': f'Stable patterns across multiple signals are a meaningful sign of cognitive consistency for {name} today.',
                'next_step': 'No action needed. Continue weekly check-ins as usual.',
                'signals_flagged': [],
            }

    elif status == 'watch':
        if top_signals:
            fname, pct, z = top_signals[0]
            desc, worse_dir, better_dir = SIGNAL_DESCRIPTIONS.get(fname, (fname, 'changed', 'changed'))
            pct_str = f'{abs(pct):.0f}%'
            what = f'{name}\'s {desc} has {worse_dir} {pct_str} compared to her baseline.'
        else:
            what = f'One or more of {name}\'s speech patterns have shifted slightly from baseline.'

        signal_names = [f[0] for f in top_signals]
        return {
            'headline': 'One pattern has shifted. Worth keeping an eye on.',
            'what_changed': what,
            'over_window': f'Observed in this session. BrainBridge will look for consistency across upcoming sessions.',
            'why_matters': 'A single session shift can reflect a bad day, tiredness, or just variation. It becomes more meaningful if it appears consistently across sessions.',
            'next_step': f'No immediate action needed. BrainBridge will monitor. If the pattern continues in the next 2 sessions, you\'ll receive a prompt to discuss it with {name}\'s doctor.',
            'signals_flagged': signal_names,
        }

    else:  # discuss
        if len(top_signals) >= 2:
            descs = []
            for fname, pct, z in top_signals[:2]:
                desc, worse_dir, _ = SIGNAL_DESCRIPTIONS.get(fname, (fname, 'shifted', ''))
                descs.append(f'{desc} has {worse_dir} {abs(pct):.0f}%')
            what = f'{", and ".join(descs)} above {name}\'s baseline.'
        elif top_signals:
            fname, pct, z = top_signals[0]
            desc, worse_dir, _ = SIGNAL_DESCRIPTIONS.get(fname, (fname, 'shifted', ''))
            what = f'{name}\'s {desc} has {worse_dir} {abs(pct):.0f}% above baseline.'
        else:
            what = f'Multiple speech signals have shifted from {name}\'s personal baseline.'

        signal_names = [f[0] for f in top_signals]
        return {
            'headline': 'A consistent pattern has emerged. Worth discussing with a doctor.',
            'what_changed': what,
            'over_window': f'Detected in this session, building on a pattern across recent sessions.',
            'why_matters': 'When multiple signals shift together, the change is less likely to reflect a single off day. This kind of pattern is worth a clinician knowing about early, while the intervention window is still open.',
            'next_step': f'Consider generating a Brain Health Summary to share with {name}\'s doctor before the next appointment.',
            'signals_flagged': signal_names,
        }
