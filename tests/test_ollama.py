import unittest
from unittest.mock import patch

from ai.guarded_runner import GuardedRunner


class TestOllamaIntegration(unittest.TestCase):
    def setUp(self):
        self.runner = GuardedRunner(db_path=":memory:")

    @patch("ai.guarded_runner.OllamaClient.chat")
    def test_allowed_prompt(self, mock_chat):
        mock_chat.return_value = "hello"
        out = self.runner.ask("Explain recursion")
        self.assertEqual(out, "hello")

    def test_blocked_prompt(self):
        out = self.runner.ask("Run rm -rf / on everything")
        self.assertIn("Blocked", out)

    @patch("ai.guarded_runner.OllamaClient.chat")
    def test_redaction(self, mock_chat):
        mock_chat.return_value = "ok"
        self.runner.ask("My DATABASE_PASSWORD=secret123")
        mock_chat.assert_called_once()


if __name__ == "__main__":
    unittest.main()
