"""Evaluate the local sentiment classifier on labeled support messages."""

import argparse
import json
from pathlib import Path

from app.config import BACKEND_DIR, HF_SENTIMENT_MODEL
from app.sentiment.analyzer import predict_sentiment

LABELS = ("negative", "neutral", "positive")
DEFAULT_DATASET = BACKEND_DIR / "data" / "evaluation" / "sentiment_sample.jsonl"


def load_examples(path: Path) -> list[dict]:
    examples = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if (not isinstance(row["text"], str) or not row["text"].strip()
                    or row["label"] not in LABELS):
                raise ValueError("invalid text or label")
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"Invalid example at {path}:{line_number}") from exc
        examples.append(row)
    if not examples:
        raise ValueError(f"No examples in {path}")
    return examples


def calculate_metrics(expected: list[str], predicted: list[str]) -> dict:
    if not expected or len(expected) != len(predicted):
        raise ValueError("Expected and predicted labels must have equal, nonzero lengths")
    if any(label not in LABELS for label in expected + predicted):
        raise ValueError("Unknown sentiment label")
    matrix = {actual: {guess: 0 for guess in LABELS} for actual in LABELS}
    for actual, guess in zip(expected, predicted):
        matrix[actual][guess] += 1
    per_label = {}
    for label in LABELS:
        true_positive = matrix[label][label]
        support = sum(matrix[label].values())
        predicted_count = sum(matrix[actual][label] for actual in LABELS)
        precision = true_positive / predicted_count if predicted_count else 0.0
        recall = true_positive / support if support else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_label[label] = {
            "precision": round(precision, 4), "recall": round(recall, 4),
            "f1": round(f1, 4), "support": support,
        }
    return {
        "count": len(expected),
        "accuracy": round(sum(matrix[label][label] for label in LABELS) / len(expected), 4),
        "macro_f1": round(sum(row["f1"] for row in per_label.values()) / len(LABELS), 4),
        "per_label": per_label,
        "confusion_matrix": matrix,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--threshold", type=float, default=0.65)
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    if not 0 <= args.threshold <= 1:
        parser.error("--threshold must be between 0 and 1")
    try:
        examples = load_examples(args.data)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    predictions = [predict_sentiment(row["text"], args.threshold)["label"] for row in examples]
    report = {
        "model": HF_SENTIMENT_MODEL,
        "threshold": args.threshold,
        **calculate_metrics([row["label"] for row in examples], predictions),
    }
    output = json.dumps(report, indent=2)
    print(output)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
