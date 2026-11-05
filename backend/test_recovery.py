import unittest
from unittest.mock import patch

from agents.recovery import analyze_execution_failure


class RecoveryTests(unittest.TestCase):

    @patch("agents.recovery.reasoning_deployment", return_value="reasoning-model")
    @patch(
        "agents.recovery.ask_gpt",
        return_value='{"diagnosis":"The location is invalid.","suggested_actions":[]}'
    )
    def test_redacts_cli_error_and_uses_reasoning_deployment(
        self, ask_gpt, reasoning_deployment
    ):
        plan = {
            "request": "Create a storage account",
            "actions": [{"service": "storage", "action": "create"}],
        }
        results = [{
            "success": False,
            "return_code": 1,
            "stderr": 'accessKey="private-value" Bearer token-value invalid location',
        }]

        result = analyze_execution_failure(plan["request"], plan, results)

        self.assertEqual(result["diagnosis"], "The location is invalid.")
        self.assertEqual(ask_gpt.call_args.kwargs["deployment"], "reasoning-model")
        prompt = ask_gpt.call_args.args[0]
        self.assertNotIn("private-value", prompt)
        self.assertNotIn("token-value", prompt)
        self.assertIn("[REDACTED]", prompt)

    @patch("agents.recovery.reasoning_deployment", return_value="reasoning-model")
    @patch("agents.recovery.ask_gpt", side_effect=RuntimeError("model unavailable"))
    def test_analysis_failure_is_reported_without_raising(
        self, ask_gpt, reasoning_deployment
    ):
        result = analyze_execution_failure(
            "Create a VM",
            {"actions": [{"service": "vm"}]},
            [{"success": False, "return_code": 1, "stderr": "failed"}],
        )

        self.assertEqual(result["suggested_actions"], [])
        self.assertIn("unavailable", result["diagnosis"])