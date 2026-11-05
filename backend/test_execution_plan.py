import unittest
from unittest.mock import patch

from agents.executor import execute_plan


class ExecutionPlanTests(unittest.TestCase):

    @patch("agents.executor.analyze_execution_failure")
    @patch("agents.executor.execute_action")
    def test_stops_after_first_failed_action_and_analyzes_failure(
        self, execute_action, analyze_failure
    ):
        plan = {
            "request": "Create a resource group and storage account",
            "actions": [{"service": "resource_group"}, {"service": "storage"}],
        }
        execute_action.return_value = {
            "success": False,
            "return_code": 1,
            "stdout": "",
            "stderr": "invalid location",
        }
        analyze_failure.return_value = {
            "diagnosis": "Review the location",
            "suggested_actions": [],
        }

        result = execute_plan(plan, approval_id="approval-test")

        self.assertFalse(result["success"])
        self.assertEqual(len(result["results"]), 1)
        execute_action.assert_called_once()
        analyze_failure.assert_called_once_with(plan["request"], plan, result["results"])