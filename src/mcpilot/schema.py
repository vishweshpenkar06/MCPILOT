from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Tool(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    input_schema: dict[str, Any] = Field(alias="inputSchema")


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool: str | None
    arguments: dict[str, Any] = Field(default_factory=dict)
    reason: str | None = None

    @model_validator(mode="after")
    def check_abstention(self) -> ToolCall:
        if self.tool is None:
            if self.arguments:
                raise ValueError("arguments must be empty when tool is null")
            if not self.reason or not self.reason.strip():
                raise ValueError("reason is required when tool is null")
        elif self.reason is not None:
            raise ValueError("reason must be null when a tool is selected")
        return self


class EvalRecord(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    id: str = Field(min_length=1)
    partition: Literal["train", "validation", "test"]
    case_type: Literal["seen", "unseen", "no_tool"]
    query: str = Field(min_length=1)
    tools: list[Tool] = Field(min_length=12, max_length=12)
    gold: ToolCall
    reference_at: datetime
    tags: list[str] = Field(default_factory=list)
    authored_by: str | None = None

    @model_validator(mode="after")
    def check_gold_tool(self) -> EvalRecord:
        names = {tool.name for tool in self.tools}
        if len(names) != len(self.tools):
            raise ValueError("tool names must be unique")
        if self.gold.tool is not None and self.gold.tool not in names:
            raise ValueError("gold tool must be one of the candidate tools")
        if self.case_type == "no_tool" and self.gold.tool is not None:
            raise ValueError("no_tool records must have gold.tool=null")
        if self.case_type != "no_tool" and self.gold.tool is None:
            raise ValueError("seen/unseen records must have a gold tool")
        return self
