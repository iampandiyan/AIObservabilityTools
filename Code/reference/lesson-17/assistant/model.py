"""The pretend AI model, and the wrapper around each tool."""
import os
import random
import time
from contextlib import contextmanager


import metrics
from telemetry import tracer

MODEL = "demo-mini"                       # a pretend model, so no key and no money
PRICE_PER_1000 = {"input": 0.00015, "output": 0.0006}   # made-up prices for the lesson
# Private data: question and answer text is NOT put into traces unless you ask for it
CAPTURE_TEXT = os.getenv("CAPTURE_TEXT", "false") == "true"


class ModelError(Exception):
    pass


def model_call(purpose, prompt, answer, delay=None, fail=False):
    """The pretend model. It waits and returns the answer it was given."""
    with tracer.start_as_current_span(f"chat {MODEL}") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", MODEL)
        span.set_attribute("assistant.purpose", purpose)
        started = time.perf_counter()
        outcome = "error"
        try:
            time.sleep(delay if delay is not None else random.uniform(0.2, 0.7))
            if fail:
                raise ModelError("The model is overloaded (pretend)")
            outcome = "ok"
        finally:
            metrics.MODEL_CALLS.labels(purpose, MODEL, outcome).inc()
            metrics.MODEL_SECONDS.labels(purpose).observe(time.perf_counter() - started)

        used = {"input": 200 + len(prompt) // 4 + random.randint(0, 80), "output": 20 + len(answer) // 4}
        for direction, count in used.items():
            span.set_attribute(f"gen_ai.usage.{direction}_tokens", count)
            metrics.TOKENS.labels(purpose, direction).inc(count)
            metrics.COST.labels(purpose).inc(count / 1000 * PRICE_PER_1000[direction])
        if CAPTURE_TEXT:
            span.set_attribute("assistant.prompt", prompt)
            span.set_attribute("assistant.answer", answer)
        return answer


@contextmanager
def tool_call(name):
    """Everything a tool does passes through here."""
    with tracer.start_as_current_span(f"execute_tool {name}") as span:
        span.set_attribute("gen_ai.operation.name", "execute_tool")
        span.set_attribute("gen_ai.tool.name", name)
        outcome = "error"
        try:
            yield span
            outcome = "ok"
        finally:
            metrics.TOOL_CALLS.labels(name, outcome).inc()
