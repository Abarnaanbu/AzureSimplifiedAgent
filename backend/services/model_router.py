import re

from config import settings


_COMPLEX_REQUEST = re.compile(
    r"\b(multiple|multi[- ]resource|multi[- ]step|then|private endpoint|"
    r"virtual network|subnet|foundry|recover|self[- ]heal)\b",
    re.IGNORECASE,
)
_RESOURCE_MENTIONS = re.compile(
    r"\b(storage account|function app|virtual machine|vm|resource group|"
    r"key vault|subnet|virtual network|container instance)\b",
    re.IGNORECASE,
)


def reasoning_deployment() -> str | None:
    return settings.OPENAI_REASONING_DEPLOYMENT or settings.OPENAI_DEPLOYMENT


def select_deployment(request: str) -> str | None:
    resource_mentions = _RESOURCE_MENTIONS.findall(request)
    if _COMPLEX_REQUEST.search(request) or len(resource_mentions) > 1:
        return reasoning_deployment()
    return settings.OPENAI_FAST_DEPLOYMENT or settings.OPENAI_DEPLOYMENT