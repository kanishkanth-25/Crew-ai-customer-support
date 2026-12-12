"""Fast, dependency-free sentiment hints used as classifier input."""
NEGATIVE = {"angry", "frustrated", "unacceptable", "broken", "failed", "urgent", "refund", "cancel", "disappointed", "terrible", "hate", "stuck"}
POSITIVE = {"thanks", "thank", "great", "love", "excellent", "happy", "wonderful"}

def analyze_sentiment(text: str) -> str:
    words = set(text.lower().replace("!", " ").replace("?", " ").split())
    score = len(words & POSITIVE) - len(words & NEGATIVE)
    return "negative" if score < 0 else "positive" if score > 0 else "neutral"
