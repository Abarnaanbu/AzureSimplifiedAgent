import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

class AzureAction(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    service: Literal["resource_group", "storage", "vm", "function_app"]
    action: Literal["create"]
    resource_name: str = Field(min_length=1, max_length=64)
    resource_group: str = Field(min_length=1, max_length=90)
    location: str = Field(min_length=2, max_length=40)
    parameters: dict[str, str] = Field(default_factory=dict)

    @field_validator("resource_name")
    @classmethod
    def validate_resource_name(cls, value: str, info):
        service = info.data.get("service")
        pattern = r"[a-z0-9]{3,24}" if service == "storage" else r"[A-Za-z0-9][A-Za-z0-9._()-]{0,63}"
        if not re.fullmatch(pattern, value):
            raise ValueError("Invalid resource name for the selected service")
        return value

    @field_validator("resource_group")
    @classmethod
    def validate_resource_group(cls, value: str):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._()-]{0,89}", value):
            raise ValueError("Invalid resource group name")
        return value

    @field_validator("location")
    @classmethod
    def validate_location(cls, value: str):
        if not re.fullmatch(r"[a-z0-9-]+", value):
            raise ValueError("Location must be an Azure location identifier")
        return value

    @model_validator(mode="after")
    def validate_parameters(self):
        if self.service == "function_app":
            storage_name = self.parameters.get("storage_account")
            if not storage_name or not re.fullmatch(r"[a-z0-9]{3,24}", storage_name):
                raise ValueError("function_app requires a valid storage_account parameter")
            if set(self.parameters) != {"storage_account"}:
                raise ValueError("Unsupported function_app parameters")
        elif self.parameters:
            raise ValueError("Parameters are not supported for this service")
        return self


class AzurePlan(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    request: str = Field(default="", max_length=1000)
    actions: list[AzureAction] = Field(min_length=1, max_length=8)


class FailureAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    diagnosis: str = Field(min_length=1, max_length=2000)
    suggested_actions: list[AzureAction] = Field(default_factory=list, max_length=8)