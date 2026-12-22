import unittest
from unittest.mock import patch

from app.sentiment.analyzer import analyze_sentiment, label_prediction, predict_sentiment
from app.sentiment.evaluate import calculate_metrics, load_examples, DEFAULT_DATASET


class SentimentTests(unittest.TestCase):
    def test_label_mapping_and_threshold(self):
        self.assertEqual(label_prediction("POSITIVE", 0.9), "positive")
        self.assertEqual(label_prediction("LABEL_0", 0.9), "negative")
        self.assertEqual(label_prediction("NEGATIVE", 0.64), "neutral")
        self.assertEqual(label_prediction("NEGATIVE", 0.65), "negative")
        with self.assertRaises(ValueError):
            label_prediction("POSITIVE", 0.9, 1.1)

    @patch("app.sentiment.analyzer._classifier")
    def test_prediction_without_model_download(self, classifier):
        classifier.return_value.return_value = [{"label": "NEGATIVE", "score": 0.92}]
        self.assertEqual(analyze_sentiment("Broken"), "negative")
        self.assertEqual(predict_sentiment("Broken")["confidence"], 0.92)
        classifier.reset_mock()
        self.assertEqual(analyze_sentiment("  "), "neutral")
        classifier.assert_not_called()

    def test_metrics(self):
        report = calculate_metrics(
            ["negative", "neutral", "positive"],
            ["negative", "positive", "positive"],
        )
        self.assertEqual(report["accuracy"], 0.6667)
        self.assertEqual(report["confusion_matrix"]["neutral"]["positive"], 1)
        self.assertEqual(report["per_label"]["negative"]["f1"], 1.0)
        self.assertEqual(report["per_label"]["neutral"]["recall"], 0.0)

    def test_sample_dataset(self):
        examples = load_examples(DEFAULT_DATASET)
        self.assertEqual({row["label"] for row in examples}, {"negative", "neutral", "positive"})


if __name__ == "__main__":
    unittest.main()
