"""Lazy Hugging Face sentiment classifier for incoming support messages."""

from functools import lru_cache

from app.config import HF_SENTIMENT_MODEL


@lru_cache(maxsize=1)
def _classifier():
    # Load the model only when the first ticket is analyzed, not at API startup.
    from transformers import pipeline

    return pipeline(
        task="sentiment-analysis",
        model=HF_SENTIMENT_MODEL,
    )


def analyze_sentiment(text: str) -> str:
    """Return positive, negative, or neutral based on model confidence.

    The configured SST-2 model is English and only predicts positive/negative.
    Low-confidence predictions are reported as neutral.
    """
    return predict_sentiment(text)["label"]


def label_prediction(label: str, confidence: float, threshold: float = 0.65) -> str:
    """Map the configured binary model's output to the app's three labels."""
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    if confidence < threshold:
        return "neutral"
    label = label.lower()
    if label in {"positive", "label_1"}:
        return "positive"
    if label in {"negative", "label_0"}:
        return "negative"
    return "neutral"


def predict_sentiment(text: str, threshold: float = 0.65) -> dict:
    """Return the app label and raw model confidence for evaluation."""
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    if not text or not text.strip():
        return {"label": "neutral", "confidence": None, "model_label": None}
    result = _classifier()(text[:4000], truncation=True, max_length=512)[0]
    confidence = float(result["score"])
    return {
        "label": label_prediction(result["label"], confidence, threshold),
        "confidence": confidence,
        "model_label": result["label"],
    }
