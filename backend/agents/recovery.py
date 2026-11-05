import json
import re

from models.action_model import FailureAnalysis
from services.model_router import reasoning_deployment
from services.openai_service import ask_gpt
from services.prompt_templates import AZURE_FAILURE_ANALYSIS_PROMPT


_SENSITIVE_VALUE = re.compile(
    r'(?i)(access[_-]?key|password|secret|token|connectionstring|authorization)'
    r'(["\']?\s*[:=]\s*["\']?)[^,"\'\s}]+',
)
_BEARER_VALUE = re.compile(r"(?i)bearer\s+\S+")


def _safe_error_text(value: str) -> str:
    redacted = _SENSITIVE_VALUE.sub(r"\1\2[REDACTED]", value)
    redacted = _BEARER_VALUE.sub("Bearer [REDACTED]", redacted)
    return redacted[:4000]


def analyze_execution_failure(request: str, plan: dict, results: list[dict]) -> dict:
    failed_result = next((result for result in results if not result["success"]), None)
    if failed_result is None:
        return {"diagnosis": "No failed CLI step was found.", "suggested_actions": []}

    prompt = AZURE_FAILURE_ANALYSIS_PROMPT.format(
        request=request,
        actions=json.dumps(plan["actions"]),
        failure=json.dumps({
            "return_code": failed_result.get("return_code"),
            "stderr": _safe_error_text(failed_result.get("stderr", "")),
        }),
    )

    try:
        response = ask_gpt(
            prompt,
            deployment=reasoning_deployment(),
            json_mode=True,
        )
        if not response:
            raise ValueError("The reasoning model returned an empty response")
        return FailureAnalysis.model_validate_json(response).model_dump()
    except Exception:
        return {
            "diagnosis": "Automated failure analysis was unavailable. Review the CLI error and retry with a new approved plan.",
            "suggested_actions": [],
        }