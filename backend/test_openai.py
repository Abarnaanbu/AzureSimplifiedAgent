import unittest
from unittest.mock import patch

from services.openai_service import ask_gpt


class OpenAITests(unittest.TestCase):

	@patch("services.openai_service.client.chat.completions.create")
	def test_returns_model_text(self, create_completion):
		create_completion.return_value.choices = [
			type("Choice", (), {"message": type("Message", (), {"content": "Hello"})()})()
		]

		self.assertEqual(ask_gpt("Say Hello"), "Hello")