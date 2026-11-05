import unittest
from unittest.mock import patch

from agents.executor import execute_action
from services.command_builder import build_command


class ExecutionTests(unittest.TestCase):

    def test_builder_returns_argument_list(self):
        command = build_command({
            "service": "storage",
            "action": "create",
            "resource_name": "stgdemo01",
            "resource_group": "rg-demo",
            "location": "eastus",
            "parameters": {}
        })

        self.assertEqual(command[:4], ["az", "storage", "account", "create"])
        self.assertIn("--output", command)

    def test_executor_does_not_call_live_azure_in_test(self):
        action = {
            "service": "storage",
            "action": "create",
            "resource_name": "stgdemo01",
            "resource_group": "rg-demo",
            "location": "eastus",
            "parameters": {}
        }
        result = {"success": True, "stdout": "{}", "stderr": "", "return_code": 0}

        with patch("agents.executor.settings.AZURE_SUBSCRIPTION_ID", "subscription-test"):
            with patch("agents.executor.verify_azure_subscription") as preflight:
                with patch("agents.executor.execute_azure_command", return_value=result) as run_command:
                    with patch("agents.executor.log_execution"):
                        self.assertEqual(
                            execute_action(action, approval_id="approval-test"), result
                        )

        preflight.assert_called_once_with("subscription-test")
        run_command.assert_called_once()
        self.assertIn("--subscription", run_command.call_args.args[0])

    def test_builder_rejects_non_create_actions(self):
        with self.assertRaises(ValueError):
            build_command({
                "service": "storage",
                "action": "delete",
                "resource_name": "stgdemo01",
                "resource_group": "rg-demo",
                "location": "eastus",
                "parameters": {}
            })