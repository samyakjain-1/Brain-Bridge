"""
Seed the database with Margaret & Linda's 16-week demo scenario.
This creates realistic session data showing the progression from
baseline → watch → discuss, matching the PRD's demo script exactly.
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from datetime import datetime, timedelta, timezone
from app.database import engine, SessionLocal, Base
from app.models import User, Person, Session, SessionFeature, Baseline, Insight
import random
import math

random.seed(42)

# Feature definitions with baseline ranges
FEATURES = {
    "speech_rate": {"baseline_mean": 3.8, "baseline_std": 0.3, "unit": "syl/sec", "label": "Speech Rate", "domain": "Processing Speed"},
    "mean_pause_duration": {"baseline_mean": 0.45, "baseline_std": 0.08, "unit": "sec", "label": "Mean Pause Duration", "domain": "Processing Latency"},
    "pause_before_nouns": {"baseline_mean": 0.52, "baseline_std": 0.10, "unit": "sec", "label": "Pause Before Nouns", "domain": "Semantic Memory / Lexical Access"},
    "filled_pause_rate": {"baseline_mean": 0.03, "baseline_std": 0.01, "unit": "rate", "label": "Filled Pause Rate", "domain": "Executive Function / Fluency"},
    "phonation_ratio": {"baseline_mean": 0.72, "baseline_std": 0.05, "unit": "ratio", "label": "Phonation Ratio", "domain": "Motor / Respiratory Function"},
    "f0_variability": {"baseline_mean": 42.0, "baseline_std": 6.0, "unit": "Hz", "label": "Pitch Variability", "domain": "Affective Processing / Engagement"},
    "articulation_rate": {"baseline_mean": 4.5, "baseline_std": 0.4, "unit": "syl/sec", "label": "Articulation Rate", "domain": "Motor Speech"},
    "spectral_centroid_trend": {"baseline_mean": -0.5, "baseline_std": 1.2, "unit": "slope", "label": "Spectral Centroid Trend", "domain": "Vocal Quality / Effort"},
    "intensity_variability": {"baseline_mean": 8.5, "baseline_std": 1.5, "unit": "dB", "label": "Intensity Variability", "domain": "Engagement / Affective Range"},
    "vocabulary_richness": {"baseline_mean": 0.68, "baseline_std": 0.05, "unit": "TTR", "label": "Vocabulary Richness (TTR)", "domain": "Semantic Memory / Lexical Range"},
    "mean_sentence_length": {"baseline_mean": 12.5, "baseline_std": 2.0, "unit": "words", "label": "Mean Sentence Length", "domain": "Syntactic Processing"},
    "pronoun_noun_ratio": {"baseline_mean": 0.35, "baseline_std": 0.06, "unit": "ratio", "label": "Pronoun-to-Noun Ratio", "domain": "Semantic Memory"},
}

# Week-by-week scenario (matching PRD Section 13)
WEEK_SCENARIOS = [
    # Weeks 1-4: Onboarding, collecting baseline
    {"week": 1, "status": "normal", "cws": None, "notes": "First session — warm and comfortable", "drift": {}},
    {"week": 2, "status": "normal", "cws": None, "notes": "Getting comfortable with the routine", "drift": {}},
    {"week": 3, "status": "normal", "cws": None, "notes": "Engaging storytelling about childhood", "drift": {}},
    {"week": 4, "status": "normal", "cws": None, "notes": "Strong session, vivid descriptions", "drift": {}},
    # Weeks 5-8: Baseline establishing
    {"week": 5, "status": "normal", "cws": 98, "notes": "Baseline beginning to form", "drift": {}},
    {"week": 6, "status": "normal", "cws": 97, "notes": "Consistent with emerging baseline", "drift": {}},
    {"week": 7, "status": "normal", "cws": 99, "notes": "Particularly strong session", "drift": {}},
    {"week": 8, "status": "normal", "cws": 98, "notes": "Baseline established after 30 sessions", "drift": {}},
    # Week 9: Mild cold
    {"week": 9, "status": "normal", "cws": 94, "notes": "Mild cold, slightly lower energy",
     "tags": ["illness"],
     "drift": {"phonation_ratio": -0.06, "speech_rate": -0.15}},
    # Week 10: Recovery
    {"week": 10, "status": "normal", "cws": 98, "notes": "Fully recovered, strong session", "drift": {}},
    # Week 11: Normal
    {"week": 11, "status": "normal", "cws": 97, "notes": "Warm, engaged storytelling", "drift": {}},
    # Week 12: First subtle shift
    {"week": 12, "status": "watch", "cws": 89, "notes": "First subtle shift noticed",
     "drift": {
         "pause_before_nouns": 0.18,     # +18% (from baseline)
         "mean_pause_duration": 0.12,
         "vocabulary_richness": -0.04,
         "speech_rate": -0.08,
     }},
    # Week 13: Pattern continues
    {"week": 13, "status": "watch", "cws": 84, "notes": "Pattern continues — vocabulary variety declining",
     "drift": {
         "pause_before_nouns": 0.22,     # +22%
         "vocabulary_richness": -0.09,   # TTR -9%
         "mean_pause_duration": 0.15,
         "speech_rate": -0.12,
         "mean_sentence_length": -0.08,
         "filled_pause_rate": 0.10,
     }},
    # Week 14: Alert triggered - DISCUSS
    {"week": 14, "status": "discuss", "cws": 76, "notes": "Alert triggered — 3 consecutive flagged sessions",
     "drift": {
         "pause_before_nouns": 0.41,     # +41% — THE KEY NUMBER
         "vocabulary_richness": -0.12,
         "mean_pause_duration": 0.28,
         "filled_pause_rate": 0.18,
         "speech_rate": -0.18,
         "mean_sentence_length": -0.15,
         "pronoun_noun_ratio": 0.12,
         "f0_variability": -0.08,
         "articulation_rate": -0.10,
         "intensity_variability": -0.06,
         "spectral_centroid_trend": -0.05,
     }},
    # Week 15: Report shared
    {"week": 15, "status": "discuss", "cws": 74, "notes": "Report generated and shared with GP",
     "drift": {
         "pause_before_nouns": 0.44,
         "vocabulary_richness": -0.14,
         "mean_pause_duration": 0.30,
         "filled_pause_rate": 0.20,
         "speech_rate": -0.20,
         "mean_sentence_length": -0.18,
         "pronoun_noun_ratio": 0.15,
         "f0_variability": -0.10,
         "articulation_rate": -0.12,
         "intensity_variability": -0.08,
         "spectral_centroid_trend": -0.06,
     }},
    # Week 16: Action taken
    {"week": 16, "status": "discuss", "cws": 73, "notes": "Specialist appointment scheduled in 2 weeks",
     "drift": {
         "pause_before_nouns": 0.45,
         "vocabulary_richness": -0.15,
         "mean_pause_duration": 0.32,
         "filled_pause_rate": 0.22,
         "speech_rate": -0.22,
         "mean_sentence_length": -0.20,
         "pronoun_noun_ratio": 0.16,
         "f0_variability": -0.11,
         "articulation_rate": -0.14,
         "intensity_variability": -0.09,
         "spectral_centroid_trend": -0.07,
     }},
]

# Insight templates
INSIGHT_TEMPLATES = {
    "normal_baseline_building": {
        "headline": "{name} is settling into a comfortable pattern.",
        "what_changed": "Collecting baseline data across all 12 speech signals. Each session adds to {name}'s personal profile.",
        "over_window": "Session {count} of the onboarding period.",
        "why_matters": "A personal baseline requires multiple sessions to form an accurate picture of {name}'s natural speech patterns. This takes about 30 sessions.",
        "next_step": "No action needed. Continue weekly check-ins as usual."
    },
    "normal_established": {
        "headline": "{name} is speaking at her personal baseline.",
        "what_changed": "All 12 signals are within {name}'s normal range.",
        "over_window": "This week's session is consistent with her last {window} sessions.",
        "why_matters": "Stable patterns across multiple signals are a meaningful sign of cognitive consistency. No change is detected.",
        "next_step": "No action needed. Continue weekly check-ins as usual."
    },
    "normal_illness": {
        "headline": "{name}'s session shows minor variation, consistent with feeling unwell.",
        "what_changed": "Phonation ratio is slightly below {name}'s baseline. This is expected during illness.",
        "over_window": "This session only. Previous sessions were within normal range.",
        "why_matters": "Minor voice quality changes during illness are natural and not a signal of cognitive change. This session has been tagged as 'illness' and will be weighted accordingly.",
        "next_step": "No action needed. Tagged session will not affect baseline. Continue check-ins when {name} feels better."
    },
    "watch": {
        "headline": "One pattern has shifted. Worth keeping an eye on.",
        "what_changed": "Pause duration before key words has increased {pct}% above {name}'s 30-day baseline.",
        "over_window": "Present in {count} of the last {total} sessions.",
        "why_matters": "Pauses before nouns and names are a known early indicator of word retrieval effort. A single occurrence means little. Appearing across sessions carries more weight.",
        "next_step": "No immediate action. BrainBridge will monitor. If the pattern continues over 2 more sessions, you'll receive a prompt to discuss it with {name}'s doctor."
    },
    "discuss": {
        "headline": "A consistent pattern has emerged over the last four weeks.",
        "what_changed": "Word retrieval hesitations have increased {pct}% above baseline. Vocabulary variety has declined moderately. Sentence length is shorter than {name}'s personal norm.",
        "over_window": "Consistent across {count} of the last {total} sessions — approximately {weeks} weeks.",
        "why_matters": "When multiple signals shift in the same direction across consecutive sessions, the change is less likely to reflect a single bad day. This is the kind of pattern worth a clinician knowing about early, while the intervention window is still open.",
        "next_step": "Generate and share a Brain Health Summary before {name}'s next appointment. A note to her GP now could mean earlier evaluation and more options."
    }
}

SAMPLE_TRANSCRIPTS = [
    "Oh, the place I loved as a child... that would be my grandmother's garden. It was behind her house in Vermont, and it had these tall sunflowers that seemed to touch the sky. I remember the smell of the earth after rain, and the way the light came through the maple trees in the afternoon. There was a little stone bench where I'd sit and read, and you could hear the creek just beyond the fence. It was my favorite place in the whole world.",
    "My favorite meal... that's easy. Sunday dinners at my parents' house. My mother would start cooking early in the morning, and by noon the whole house smelled like roast chicken and herbs. We'd all sit around the big oak table — my father at the head, my brothers arguing about baseball, and my mother bringing out dish after dish. The mashed potatoes were always perfect. I've never been able to make them quite like she did.",
    "Our first apartment was tiny — just two rooms above a bakery on Main Street. Every morning we'd wake up to the smell of fresh bread. The walls were thin, and you could hear the couple next door playing their radio. But we loved it. We painted the kitchen yellow, and my husband built shelves for all my books. We didn't have much, but we had each other, and that little place felt like paradise.",
    "Mrs. Henderson, my third-grade teacher. She was the one who taught me to love reading. She had this way of making every story come alive — she'd do voices for all the characters. She noticed I was quiet and shy, and she started lending me books from her own collection. She'd leave little notes inside: 'I think you'll love this one.' She changed my whole world.",
    "The neighborhood where I grew up was full of elm trees — big ones that made a canopy over the street. All the kids would play outside until the streetlights came on. There was a corner store where Mr. Murphy sold penny candy, and a vacant lot where we'd play kickball. Everyone knew everyone. Mrs. Callahan would wave from her porch, and old Mr. Davis would let us pick apples from his tree.",
    "A perfect weather day for me would start with sunshine and a cool breeze. I'd open the windows first thing and let the fresh air in. The sky would be that deep, clear blue you get in October. I'd spend the morning in the garden, maybe deadheading the roses. In the afternoon, I'd sit on the porch with a glass of iced tea and watch the clouds drift by. The temperature would be just right — warm enough for short sleeves but cool enough to be comfortable.",
    "Let me tell you about the trip to... um... that lake. The big lake up north. We drove for hours and then the car... it made a funny noise. We had to stop at a gas station. The man there was very nice. He fixed the... the thing under the hood. We finally got to the lake and it was... it was beautiful. The water was so... what's the word... clear. We could see the fish swimming.",
    "My kitchen right now... well, there's the... the thing where you put the dishes. And the... you know, the big cold box. It's white. And on the counter there's a bowl of... those round fruits. Red ones and green ones. The window above the... the water place... it looks out at the backyard. There are some cups on the... the thing next to the cold box.",
]


def seed_database():
    """Create the full Margaret & Linda demo scenario."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Create user (Linda)
        linda = User(name="Linda Morrison", email="linda@demo.brainbridge.app")
        db.add(linda)
        db.commit()
        db.refresh(linda)

        # Create person (Margaret)
        margaret = Person(
            user_id=linda.id,
            name="Margaret",
            age=74,
            language="en",
            relationship_to_user="mother"
        )
        db.add(margaret)
        db.commit()
        db.refresh(margaret)

        print(f"✓ Created user: Linda Morrison (id={linda.id})")
        print(f"✓ Created person: Margaret (id={margaret.id})")

        # Create baselines (established at week 8)
        for fname, fdata in FEATURES.items():
            baseline = Baseline(
                person_id=margaret.id,
                feature_name=fname,
                mean=fdata["baseline_mean"],
                std=fdata["baseline_std"],
                ewma_value=fdata["baseline_mean"],
                session_count=30,
            )
            db.add(baseline)
        db.commit()
        print(f"✓ Created {len(FEATURES)} baseline entries")

        # Create sessions for each week (4 sessions per week for first 8 weeks = 32 sessions)
        base_date = datetime(2026, 1, 5, 10, 0, 0, tzinfo=timezone.utc)  # Sunday morning

        session_count = 0
        for scenario in WEEK_SCENARIOS:
            week = scenario["week"]
            sessions_this_week = 4 if week <= 8 else 1  # More sessions during baseline building

            for s_idx in range(sessions_this_week):
                session_count += 1
                session_date = base_date + timedelta(weeks=week - 1, days=s_idx)

                # Pick a transcript
                if week >= 14:
                    # Use degraded transcripts for later weeks
                    transcript_idx = random.choice([6, 7])
                else:
                    transcript_idx = session_count % len(SAMPLE_TRANSCRIPTS)

                tags = scenario.get("tags", [])

                prompt_id = session_count % 20
                from app.prompts import get_prompt
                prompt = get_prompt(prompt_id, "Margaret")

                session = Session(
                    person_id=margaret.id,
                    prompt_id=prompt_id,
                    prompt_text=prompt["text"],
                    transcript=SAMPLE_TRANSCRIPTS[transcript_idx],
                    duration=round(75 + random.uniform(0, 30), 1),
                    snr_score=round(25 + random.uniform(0, 15), 1),
                    context_tags=tags,
                    notes=scenario["notes"] if s_idx == 0 else None,
                    recorded_at=session_date,
                    week_number=week,
                )
                db.add(session)
                db.commit()
                db.refresh(session)

                # Create features for this session
                for fname, fdata in FEATURES.items():
                    drift_pct = scenario["drift"].get(fname, 0)
                    noise = random.gauss(0, fdata["baseline_std"] * 0.3)

                    # Apply drift as percentage of baseline
                    if fname in ["speech_rate", "vocabulary_richness", "mean_sentence_length",
                                 "phonation_ratio", "f0_variability", "articulation_rate",
                                 "intensity_variability"]:
                        # These decrease when declining
                        value = fdata["baseline_mean"] * (1 + drift_pct) + noise
                    elif fname in ["pause_before_nouns", "mean_pause_duration",
                                   "filled_pause_rate", "pronoun_noun_ratio"]:
                        # These increase when declining
                        value = fdata["baseline_mean"] * (1 + abs(drift_pct)) + noise
                    else:
                        value = fdata["baseline_mean"] + drift_pct * fdata["baseline_mean"] + noise

                    # Calculate z-score from baseline
                    z_score = (value - fdata["baseline_mean"]) / fdata["baseline_std"] if fdata["baseline_std"] > 0 else 0
                    percentile_change = ((value - fdata["baseline_mean"]) / fdata["baseline_mean"]) * 100

                    feature = SessionFeature(
                        session_id=session.id,
                        feature_name=fname,
                        value=round(value, 4),
                        z_score=round(z_score, 3),
                        percentile_change=round(percentile_change, 1),
                    )
                    db.add(feature)

                # Create insight (only for last session of each week)
                if s_idx == sessions_this_week - 1 and (week >= 5 or scenario["cws"] is not None):
                    status = scenario["status"]
                    name = "Margaret"

                    if status == "normal" and week <= 4:
                        template = INSIGHT_TEMPLATES["normal_baseline_building"]
                        insight_data = {
                            "headline": template["headline"].format(name=name),
                            "what_changed": template["what_changed"].format(name=name, count=session_count),
                            "over_window": template["over_window"].format(count=session_count),
                            "why_matters": template["why_matters"].format(name=name),
                            "next_step": template["next_step"],
                        }
                    elif status == "normal" and "illness" in tags:
                        template = INSIGHT_TEMPLATES["normal_illness"]
                        insight_data = {
                            "headline": template["headline"].format(name=name),
                            "what_changed": template["what_changed"].format(name=name),
                            "over_window": template["over_window"],
                            "why_matters": template["why_matters"],
                            "next_step": template["next_step"].format(name=name),
                        }
                    elif status == "normal":
                        template = INSIGHT_TEMPLATES["normal_established"]
                        insight_data = {
                            "headline": template["headline"].format(name=name),
                            "what_changed": template["what_changed"].format(name=name),
                            "over_window": template["over_window"].format(name=name, window=min(session_count, 8)),
                            "why_matters": template["why_matters"],
                            "next_step": template["next_step"],
                        }
                    elif status == "watch":
                        template = INSIGHT_TEMPLATES["watch"]
                        pct = int(abs(scenario["drift"].get("pause_before_nouns", 0.18)) * 100)
                        count = 2 if week == 12 else 2
                        insight_data = {
                            "headline": template["headline"],
                            "what_changed": template["what_changed"].format(name=name, pct=pct),
                            "over_window": template["over_window"].format(count=count, total=3),
                            "why_matters": template["why_matters"],
                            "next_step": template["next_step"].format(name=name),
                        }
                    else:  # discuss
                        template = INSIGHT_TEMPLATES["discuss"]
                        pct = int(abs(scenario["drift"].get("pause_before_nouns", 0.41)) * 100)
                        insight_data = {
                            "headline": template["headline"],
                            "what_changed": template["what_changed"].format(name=name, pct=pct),
                            "over_window": template["over_window"].format(count=4, total=5, weeks=4),
                            "why_matters": template["why_matters"],
                            "next_step": template["next_step"].format(name=name),
                        }

                    signals_flagged = [k for k, v in scenario["drift"].items() if abs(v) > 0.1]

                    insight = Insight(
                        session_id=session.id,
                        status=status,
                        cws_score=scenario["cws"],
                        signals_flagged=signals_flagged,
                        **insight_data,
                    )
                    db.add(insight)

                db.commit()

        print(f"✓ Created {session_count} sessions with features and insights")
        print(f"\n✅ Demo data seeded successfully!")
        print(f"   Person: Margaret (age 74)")
        print(f"   Caregiver: Linda Morrison")
        print(f"   Sessions: {session_count} across 16 weeks")
        print(f"   Baseline: Established at week 8")
        print(f"   Status progression: Normal → Watch (wk12) → Discuss (wk14)")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
