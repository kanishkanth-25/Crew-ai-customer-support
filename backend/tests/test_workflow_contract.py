import unittest

from app.crew.workflow_evaluation import evaluate_workflow_result


class WorkflowContractTests(unittest.TestCase):
    def test_valid_result_passes(self):
        result = {
            "ticket_id": "T-1", "customer_id": "C-1", "sentiment_hint": "negative",
            "classification": {"topic": "billing", "urgency": "high", "sentiment": "negative",
                               "summary": "Duplicate charge", "human_escalation": True},
            "knowledge_summary": {}, "draft": {"reply": ""}, "knowledge_sources": [],
            "approved": False, "reply": "", "human_escalation": True, "qa_notes": "Review",
        }
        self.assertTrue(evaluate_workflow_result(result)["passed"])

    def test_missing_or_wrong_fields_fail(self):
        report = evaluate_workflow_result({"reply": None, "human_escalation": "yes"})
        self.assertFalse(report["passed"])
        self.assertIn("classification", report["missing_fields"])
        self.assertFalse(report["checks"]["reply_is_string"])
        self.assertFalse(report["checks"]["escalation_is_boolean"])


if __name__ == "__main__":
    unittest.main()
