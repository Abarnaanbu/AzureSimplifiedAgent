import unittest
from unittest.mock import patch

from agents.planner import create_execution_plan
from config import settings
from services.model_router import select_deployment


class PlannerTests(unittest.TestCase):

    @patch("agents.planner.ask_gpt")
    def test_parses_and_validates_plan(self, ask_gpt):
        ask_gpt.return_value = (
            '{"actions":[{"service":"storage","action":"create",'
            '"resource_name":"stgdemo01","resource_group":"rg-demo",'
            '"location":"eastus","parameters":{}}]}'
        )

        result = create_execution_plan("Create storage account stgdemo01 in eastus")

        self.assertEqual(result["request"], "Create storage account stgdemo01 in eastus")
        self.assertEqual(result["actions"][0]["resource_name"], "stgdemo01")
        self.assertEqual(result["actions"][0]["service"], "storage")

    @patch("agents.planner.ask_gpt")
    def test_preserves_multiple_actions_in_order(self, ask_gpt):
        ask_gpt.return_value = (
            '{"actions":['
            '{"service":"resource_group","action":"create","resource_name":"rg-demo",'
            '"resource_group":"rg-demo","location":"eastus","parameters":{}},'
            '{"service":"storage","action":"create","resource_name":"stgdemo01",'
            '"resource_group":"rg-demo","location":"eastus","parameters":{}}]}'
        )

        result = create_execution_plan("Create a resource group and storage account in eastus")

        self.assertEqual(
            [action["service"] for action in result["actions"]],
            ["resource_group", "storage"]
        )

    @patch("agents.planner.ask_gpt", return_value='{"service":"vm"}')
    def test_rejects_incomplete_plan(self, ask_gpt):
        with self.assertRaises(ValueError):
            create_execution_plan("Create a VM")

    def test_routes_compound_requests_to_reasoning_deployment(self):
        with patch.object(settings, "OPENAI_REASONING_DEPLOYMENT", "reasoning-model"):
            self.assertEqual(
                select_deployment(
                    "Create a storage account and a virtual machine"
                ),
                "reasoning-model"
            )

    def test_invalid_fast_output_retries_reasoning_model(self):
        valid_result = (
            '{"actions":[{"service":"storage","action":"create",'
            '"resource_name":"stgdemo01","resource_group":"rg-demo",'
            '"location":"eastus","parameters":{}}]}'
        )
        with patch("agents.planner.select_deployment", return_value="fast-model"):
            with patch("agents.planner.reasoning_deployment", return_value="reasoning-model"):
                with patch(
                    "agents.planner.ask_gpt",
                    side_effect=['{"service":"storage"}', valid_result]
                ) as ask_gpt:
                    result = create_execution_plan(
                        "Create storage account stgdemo01 in eastus"
                    )

        self.assertEqual(result["actions"][0]["service"], "storage")
        self.assertEqual(ask_gpt.call_count, 2)
        self.assertEqual(ask_gpt.call_args.kwargs["deployment"], "reasoning-model")