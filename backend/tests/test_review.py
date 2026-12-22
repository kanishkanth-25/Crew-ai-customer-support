import unittest

from app.review import apply_review


def draft_result():
    return {
        "reply": "Please use the password reset link.",
        "draft": {"reply": "Please use the password reset link."},
        "approved": False,
        "human_escalation": False,
        "review_history": [],
    }


class ReviewTests(unittest.TestCase):
    def test_edit_keeps_draft_ready_and_records_audit(self):
        result, new_status = apply_review(
            draft_result(), current_status="draft_ready", reviewer_id="agent-7",
            action="edit", edited_reply="Please use the reset email.", comment="Clarified wording",
        )
        self.assertEqual(new_status, "draft_ready")
        self.assertEqual(result["reply"], "Please use the reset email.")
        self.assertEqual(result["last_review"]["reviewer_id"], "agent-7")
        self.assertEqual(result["last_review"]["previous_reply"], "Please use the password reset link.")

    def test_approve_changes_status_and_records_reviewer(self):
        result, new_status = apply_review(
            draft_result(), current_status="needs_human", reviewer_id="agent-7",
            action="approve", comment="Verified against policy",
        )
        self.assertEqual(new_status, "approved")
        self.assertTrue(result["approved"])
        self.assertFalse(result["human_escalation"])
        self.assertEqual(result["review_history"][0]["action"], "approve")

    def test_reject_requires_comment(self):
        with self.assertRaises(ValueError):
            apply_review(draft_result(), current_status="draft_ready", reviewer_id="agent-7", action="reject")

    def test_closed_tickets_cannot_be_reviewed(self):
        with self.assertRaises(ValueError):
            apply_review(draft_result(), current_status="approved", reviewer_id="agent-7", action="edit", edited_reply="x")


if __name__ == "__main__":
    unittest.main()
