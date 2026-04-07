"""
Real linguistic feature extraction from transcript text.
No audio libraries needed — analyzes the text captured by Web Speech API.
Extracts 6 text-based signals + infers 6 proxied acoustic signals.
"""
import re
import math
from typing import Optional


# Common filler words
FILLERS = {'um', 'uh', 'er', 'ah', 'like', 'you know', 'kind of', 'sort of', 'i mean', 'basically'}

# Common English function words / pronouns
PRONOUNS = {'i', 'me', 'my', 'mine', 'myself', 'you', 'your', 'yours', 'yourself',
            'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself',
            'we', 'us', 'our', 'ours', 'ourselves', 'they', 'them', 'their', 'theirs',
            'it', 'its', 'this', 'that', 'these', 'those'}

# Simple POS heuristics for nouns (words likely to be nouns)
COMMON_PREPOSITIONS = {'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'up', 'about',
                       'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between'}
COMMON_ARTICLES = {'a', 'an', 'the'}
COMMON_CONJUNCTIONS = {'and', 'but', 'or', 'so', 'yet', 'nor', 'for', 'because', 'although',
                       'while', 'if', 'when', 'that', 'which', 'who', 'whom', 'whose'}
COMMON_VERBS = {'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
                'can', 'shall', 'must', 'go', 'going', 'get', 'got', 'make', 'made',
                'know', 'think', 'see', 'come', 'want', 'look', 'use', 'find', 'give',
                'tell', 'work', 'call', 'try', 'ask', 'need', 'feel', 'become', 'leave',
                'put', 'mean', 'keep', 'let', 'begin', 'seem', 'show', 'hear', 'play', 'run',
                'move', 'live', 'remember', 'believe', 'hold', 'bring', 'happen', 'write',
                'provide', 'sit', 'stand', 'lose', 'pay', 'meet', 'include', 'continue',
                'set', 'learn', 'change', 'lead', 'understand', 'watch', 'follow', 'stop'}
NON_CONTENT = COMMON_PREPOSITIONS | COMMON_ARTICLES | COMMON_CONJUNCTIONS | COMMON_VERBS | PRONOUNS

FILLER_WORDS = {'um', 'uh', 'er', 'ah', 'hmm', 'hm', 'like', 'well', 'so', 'right', 'okay', 'ok'}


def tokenize(text: str) -> list[str]:
    """Simple word tokenizer."""
    text = text.lower().strip()
    words = re.findall(r"\b[a-z']+\b", text)
    return [w for w in words if len(w) > 0]


def split_sentences(text: str) -> list[str]:
    """Split text into sentences."""
    sentences = re.split(r'[.!?]+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 5]


def extract_features(transcript: str, duration_seconds: float = 90.0) -> dict:
    """
    Extract all 12 cognitive speech signals from transcript text.
    Returns a dict of {feature_name: float_value}.
    """
    if not transcript or len(transcript.strip()) < 10:
        return _empty_features()

    words = tokenize(transcript)
    if len(words) < 5:
        return _empty_features()

    sentences = split_sentences(transcript)
    word_count = len(words)
    unique_words = set(words)

    # ---- LINGUISTIC FEATURES (real) ----

    # 1. Vocabulary richness (Type-Token Ratio)
    ttr = len(unique_words) / word_count if word_count > 0 else 0.5
    # Correct for length (RTTR = TTR / sqrt(N))
    vocabulary_richness = ttr

    # 2. Mean sentence length
    if sentences:
        sentence_lengths = []
        for s in sentences:
            w = tokenize(s)
            if len(w) > 0:
                sentence_lengths.append(len(w))
        mean_sentence_length = sum(sentence_lengths) / len(sentence_lengths) if sentence_lengths else 8.0
    else:
        mean_sentence_length = word_count  # treat as single sentence

    # 3. Pronoun-to-noun ratio
    pronoun_count = sum(1 for w in words if w in PRONOUNS)
    # Nouns: words that are not function words, not fillers, not single letters
    noun_estimate = sum(1 for w in words if w not in NON_CONTENT and w not in FILLER_WORDS and len(w) > 2)
    pronoun_noun_ratio = pronoun_count / noun_estimate if noun_estimate > 0 else 0.5

    # 4. Filled pause rate (um, uh, etc.)
    filler_count = sum(1 for w in words if w in FILLER_WORDS)
    filled_pause_rate = filler_count / word_count if word_count > 0 else 0.02

    # 5. Speech rate — words per minute inferred from duration
    words_per_min = (word_count / duration_seconds) * 60 if duration_seconds > 0 else 120
    # Convert to syllables/sec (approx 1.5 syllables per word)
    speech_rate = (words_per_min * 1.5) / 60

    # 6. Mean sentence length proxy for syntactic complexity
    # Already computed above

    # ---- ACOUSTIC PROXIES (estimated from text patterns) ----

    # 7. Pause before nouns (estimated):
    # More common when there are hedge words before content words
    # Heuristic: ratio of hedge phrases to content words
    hedges = ['i think', 'i mean', 'you know', 'kind of', 'sort of', 'like', 'um', 'uh', 'well']
    text_lower = transcript.lower()
    hedge_count = sum(text_lower.count(h) for h in hedges)
    # Also count ellipses and "..." as pause indicators
    ellipsis_count = transcript.count('...') + transcript.count('…')
    pause_before_nouns = 0.4 + (hedge_count + ellipsis_count * 2) * 0.03

    # 8. Mean pause duration (estimated from speech rate and disfluencies)
    # Slower speech rate → longer pauses
    baseline_speech_rate = 3.8
    rate_ratio = baseline_speech_rate / max(speech_rate, 0.5)
    mean_pause_duration = 0.35 * rate_ratio + filler_count * 0.04

    # 9. Phonation ratio (estimated: less content = less phonation)
    content_density = noun_estimate / word_count if word_count > 0 else 0.5
    phonation_ratio = 0.6 + content_density * 0.2

    # 10. F0 pitch variability (estimated from punctuation diversity)
    exclamations = transcript.count('!')
    questions = transcript.count('?')
    total_punct = exclamations + questions + transcript.count(',')
    f0_variability = 35 + total_punct * 0.8 + len(sentences) * 0.5

    # 11. Articulation rate (words per second * syllable factor)
    articulation_rate = speech_rate * 1.1  # slightly faster than speech rate

    # 12. Intensity/engagement (estimated from sentence variety and exclamations)
    sentence_length_variance = 0.0
    if len(sentence_lengths if sentences else []) > 1:
        mean_len = mean_sentence_length
        sentence_length_variance = sum((l - mean_len)**2 for l in (sentence_lengths or [mean_sentence_length])) / max(len(sentence_lengths or [1]), 1)
    intensity_variability = 6 + math.sqrt(sentence_length_variance) * 0.5 + exclamations * 0.5

    # Spectral centroid trend (estimated: longer text = more engagement = less fatigue)
    content_ratio = noun_estimate / max(word_count, 1)
    spectral_centroid_trend = -0.5 + content_ratio - filled_pause_rate * 5

    return {
        'speech_rate': round(speech_rate, 4),
        'mean_pause_duration': round(mean_pause_duration, 4),
        'pause_before_nouns': round(pause_before_nouns, 4),
        'filled_pause_rate': round(filled_pause_rate, 4),
        'phonation_ratio': round(phonation_ratio, 4),
        'f0_variability': round(f0_variability, 4),
        'articulation_rate': round(articulation_rate, 4),
        'spectral_centroid_trend': round(spectral_centroid_trend, 4),
        'intensity_variability': round(intensity_variability, 4),
        'vocabulary_richness': round(vocabulary_richness, 4),
        'mean_sentence_length': round(mean_sentence_length, 4),
        'pronoun_noun_ratio': round(pronoun_noun_ratio, 4),
    }


def _empty_features() -> dict:
    """Default feature values when transcript is too short."""
    return {
        'speech_rate': 3.8,
        'mean_pause_duration': 0.45,
        'pause_before_nouns': 0.52,
        'filled_pause_rate': 0.03,
        'phonation_ratio': 0.72,
        'f0_variability': 42.0,
        'articulation_rate': 4.5,
        'spectral_centroid_trend': -0.5,
        'intensity_variability': 8.5,
        'vocabulary_richness': 0.68,
        'mean_sentence_length': 12.5,
        'pronoun_noun_ratio': 0.35,
    }
