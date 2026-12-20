from contextvars import ContextVar
import os

_usage = ContextVar("synthora_usage", default=None)


def reset_usage():
    _usage.set({
        "api_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "usage_records_available": 0,
    })


def record_usage(response):
    usage = _usage.get()
    if usage is None:
        return

    usage["api_calls"] += 1
    metadata = getattr(response, "usage_metadata", None)

    if metadata is None:
        return

    input_tokens = getattr(metadata, "prompt_token_count", None)
    output_tokens = getattr(metadata, "candidates_token_count", None)
    total_tokens = getattr(metadata, "total_token_count", None)

    if input_tokens is None and output_tokens is None:
        return

    input_tokens = int(input_tokens or 0)
    output_tokens = int(output_tokens or 0)
    total_tokens = int(total_tokens or input_tokens + output_tokens)

    usage["input_tokens"] += input_tokens
    usage["output_tokens"] += output_tokens
    usage["total_tokens"] += total_tokens
    usage["usage_records_available"] += 1


def get_usage():
    usage = dict(_usage.get() or {})
    input_rate = os.getenv("GEMINI_INPUT_USD_PER_MILLION")
    output_rate = os.getenv("GEMINI_OUTPUT_USD_PER_MILLION")

    if input_rate is not None and output_rate is not None:
        try:
            cost = (
                usage.get("input_tokens", 0) * float(input_rate)
                + usage.get("output_tokens", 0) * float(output_rate)
            ) / 1_000_000
            usage["estimated_cost_usd"] = round(cost, 8)
            usage["cost_status"] = "estimated_using_configured_rates"
        except ValueError:
            usage["cost_status"] = "invalid_pricing_configuration"
    else:
        usage["cost_status"] = "pricing_rates_not_configured"

    return usage
