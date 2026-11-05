import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app


class ChatRouteTests(unittest.TestCase):

    @patch("routes.chat.create_execution_plan")
    def test_chat_returns_ordered_multi_action_previews(self, create_plan):
        create_plan.return_value = {
            "request": "Create a resource group and storage account in eastus",
            "actions": [
                {
                    "service": "resource_group",
                    "action": "create",
                    "resource_name": "rg-demo",
                    "resource_group": "rg-demo",
                    "location": "eastus",
                    "parameters": {},
                },
                {
                    "service": "storage",
                    "action": "create",
                    "resource_name": "stgdemo01",
                    "resource_group": "rg-demo",
                    "location": "eastus",
                    "parameters": {},
                },
            ],
        }

        response = TestClient(app).post(
            "/chat",
            json={"message": "Create a resource group and storage account in eastus"},
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(len(body["actions"]), 2)
        self.assertEqual(
            [command[1:4] for command in body["command_previews"]],
            [["group", "create", "--name"], ["storage", "account", "create"]],
        )