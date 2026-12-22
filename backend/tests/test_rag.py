import unittest

from app.rag.retriever import format_context, retrieve_knowledge


class RagTests(unittest.TestCase):
    def test_format_context_preserves_sources_and_pages(self):
        context = format_context([
            {"source": "guide.pdf", "page": 3, "text": "Reset instructions"},
            {"source": "faq.md", "text": "Contact support"},
        ])
        self.assertIn("[1] Source: guide.pdf, page 3", context)
        self.assertIn("[2] Source: faq.md", context)

    def test_empty_query_returns_no_context(self):
        self.assertEqual(retrieve_knowledge("   "), [])

    def test_invalid_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            retrieve_knowledge("password", 0)


if __name__ == "__main__":
    unittest.main()
