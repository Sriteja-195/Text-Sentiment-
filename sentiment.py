"""Explainable lexicon-based sentiment analysis for MoodLens 2.0."""
import re

POSITIVE_WORDS = {
    "amazing", "awesome", "best", "beautiful", "brilliant", "calm", "clear",
    "comfortable", "delicious", "easy", "enjoy", "enjoyed", "excellent",
    "excited", "fantastic", "fast", "friendly", "glad", "good", "great",
    "happy", "helpful", "impressive", "love", "loved", "lovely", "nice",
    "perfect", "positive", "quick", "recommend", "smooth", "super", "thank",
    "thanks", "useful", "value", "wonderful", "worth", "success", "successful",
    "pleased", "fresh", "reliable", "beautifully", "comfortable"
}
NEGATIVE_WORDS = {
    "annoying", "awful", "bad", "boring", "broken", "complaint", "confusing",
    "damage", "damaged", "delay", "delayed", "disappoint", "disappointed",
    "disappointing", "difficult", "dirty", "dislike", "hate", "hated",
    "horrible", "late", "mess", "negative", "poor", "problem", "rude", "sad",
    "slow", "terrible", "uncomfortable", "unhappy", "upset", "lonely",
    "miserable", "useless", "waste", "worst", "wrong", "fail", "failed",
    "failure", "painful", "stressful", "expensive", "weak", "inferior"
}
NEGATIONS = {"not", "never", "no", "hardly", "isn't", "wasn't", "don't",
             "didn't", "can't", "couldn't", "won't", "wouldn't"}
INTENSIFIERS = {"very": 1.5, "really": 1.5, "extremely": 2.0,
                "so": 1.3, "too": 1.3, "absolutely": 2.0}
DIMINISHERS = {"slightly": 0.6, "somewhat": 0.7, "little": 0.7, "barely": 0.5}
CONTRAST_WORDS = {"but", "however", "although", "yet"}

def analyze_sentiment(text: str) -> dict:
    """Analyse text and return label, score, heuristic confidence and evidence."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please enter some text to analyse.")

    tokens = re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())
    score = 0.0
    positive_found, negative_found = [], []
    details = []
    contrast_index = max((i for i, w in enumerate(tokens) if w in CONTRAST_WORDS), default=-1)

    for i, word in enumerate(tokens):
        polarity = 1 if word in POSITIVE_WORDS else (-1 if word in NEGATIVE_WORDS else 0)
        if not polarity:
            continue
        if polarity > 0:
            positive_found.append(word)
        else:
            negative_found.append(word)

        previous = tokens[max(0, i-3):i]
        multiplier = 1.0
        for item in previous:
            if item in INTENSIFIERS:
                multiplier = max(multiplier, INTENSIFIERS[item])
            elif item in DIMINISHERS:
                multiplier = min(multiplier, DIMINISHERS[item])
        negated = any(item in NEGATIONS for item in previous)
        if negated:
            polarity *= -1
        # Give clauses after a contrast marker slightly more weight.
        if contrast_index >= 0 and i > contrast_index:
            multiplier *= 1.35
        contribution = polarity * multiplier
        score += contribution
        details.append({"word": word, "contribution": round(contribution, 2)})

    rounded_score = round(score, 2)
    if score > 0.25:
        sentiment = "Positive"
    elif score < -0.25:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    evidence = len(details)
    if evidence == 0:
        confidence = 52
    else:
        strength = min(1.0, abs(score) / max(evidence, 1))
        confidence = min(94, 55 + int(strength * 24) + min(evidence, 4) * 3)
    if sentiment == "Neutral" and evidence:
        confidence = min(82, 58 + (4 if abs(score) < 0.25 else 0) + min(evidence, 4) * 3)

    explanation = {
        "Positive": "Positive expressions outweigh negative expressions in this text.",
        "Negative": "Negative expressions outweigh positive expressions in this text.",
        "Neutral": "The text is balanced or contains no recognised sentiment words."
    }[sentiment]

    return {
        "sentiment": sentiment,
        "score": rounded_score,
        "confidence": confidence,
        "positive_words": sorted(set(positive_found)),
        "negative_words": sorted(set(negative_found)),
        "explanation": explanation,
        "evidence": details,
        "method": "Rule-based lexicon scoring"
    }
