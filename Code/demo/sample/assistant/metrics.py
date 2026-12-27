"""The assistant's own numbers. Prometheus reads them at /metrics.

Counter   = only goes up (how many).
Histogram = sorts times into buckets (how long, and p95).
Labels sort one number by a small, fixed set of values. Never use a customer ID or a question as a label.
"""
from prometheus_client import Counter, Histogram

SECONDS = (0.1, 0.25, 0.5, 1, 2, 3, 5, 8, 13)

QUESTIONS = Counter("assistant_questions_total", "Questions answered", ["topic", "outcome"])
ANSWER_SECONDS = Histogram("assistant_answer_seconds", "Time for one whole answer", ["topic"], buckets=SECONDS)

MODEL_CALLS = Counter("assistant_model_calls_total", "Calls to the AI model", ["purpose", "model", "outcome"])
MODEL_SECONDS = Histogram("assistant_model_seconds", "Time of one model call", ["purpose"], buckets=SECONDS)
TOKENS = Counter("assistant_tokens_total", "Tokens used", ["purpose", "direction"])
COST = Counter("assistant_cost_usd_total", "Estimated cost in US dollars", ["purpose"])

TOOL_CALLS = Counter("assistant_tool_calls_total", "Tools used by the assistant", ["tool", "outcome"])
SEARCHES = Counter("assistant_search_total", "Searches that found something or nothing", ["tool", "result"])
GUARDRAIL = Counter("assistant_guardrail_total", "Questions stopped or held by a safety rule", ["rule", "action"])
