from typing import Literal

from pydantic import BaseModel, Field


class CodeIssue(BaseModel):
    file: str
    line: int = Field(ge=1)
    severity: Literal["CRITICAL", "HIGH", "MEDIUM"]
    category: Literal["security", "crash", "logic"]
    issue: str
    suggested_fix: str


class ReviewResult(BaseModel):
    status: Literal["APPROVE", "REQUEST_CHANGES"]
    summary: str
    issues: list[CodeIssue] = Field(default_factory=list)


class UsageMetrics(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost_usd: float
    latency_ms: float
    json_valid: bool


class CompareResponse(BaseModel):
    baseline_output: str
    baseline_metrics: UsageMetrics
    engineered_raw: str
    engineered_parsed: ReviewResult | None
    engineered_metrics: UsageMetrics