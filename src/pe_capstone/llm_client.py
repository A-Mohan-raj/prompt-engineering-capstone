import json
import time

from openai import OpenAI
from pydantic import ValidationError

from pe_capstone.config import (
    INPUT_PRICE_PER_1M,
    NEXUS_API_KEY,
    NEXUS_BASE_URL,
    NOVA_MODEL_ID,
    OUTPUT_PRICE_PER_1M,
)
from pe_capstone.prompts import (
    BASELINE_SYSTEM_PROMPT,
    ENGINEERED_SYSTEM_PROMPT,
    build_user_prompt,
)
from pe_capstone.schemas import CompareResponse, ReviewResult, UsageMetrics

client = OpenAI(
    api_key=NEXUS_API_KEY,
    base_url=NEXUS_BASE_URL,
)


def _calculate_cost(input_tokens: int, output_tokens: int) -> float:
    input_cost = (input_tokens / 1_000_000) * INPUT_PRICE_PER_1M
    output_cost = (output_tokens / 1_000_000) * OUTPUT_PRICE_PER_1M
    return round(input_cost + output_cost, 6)


def _call_model(system_prompt: str, user_prompt: str) -> tuple[str, UsageMetrics]:
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=NOVA_MODEL_ID,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.0,
    )
    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    content = response.choices[0].message.content or ""
    usage = response.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0

    metrics = UsageMetrics(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=input_tokens + output_tokens,
        cost_usd=_calculate_cost(input_tokens, output_tokens),
        latency_ms=latency_ms,
        json_valid=False,
    )
    return content, metrics


def _parse_review(raw_text: str) -> tuple[ReviewResult | None, bool]:
    try:
        data = json.loads(raw_text)
        parsed = ReviewResult.model_validate(data)
        return parsed, True
    except (json.JSONDecodeError, ValidationError):
        return None, False


def compare_reviews(diff_text: str) -> CompareResponse:
    user_prompt = build_user_prompt(diff_text)

    baseline_output, baseline_metrics = _call_model(
        BASELINE_SYSTEM_PROMPT, user_prompt
    )
    _, baseline_valid = _parse_review(baseline_output)
    baseline_metrics.json_valid = baseline_valid

    engineered_raw, engineered_metrics = _call_model(
        ENGINEERED_SYSTEM_PROMPT, user_prompt
    )
    engineered_parsed, engineered_valid = _parse_review(engineered_raw)
    engineered_metrics.json_valid = engineered_valid

    return CompareResponse(
        baseline_output=baseline_output,
        baseline_metrics=baseline_metrics,
        engineered_raw=engineered_raw,
        engineered_parsed=engineered_parsed,
        engineered_metrics=engineered_metrics,
    )