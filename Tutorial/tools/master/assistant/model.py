"""The pretend AI model, and the wrapper around each tool."""
import os⟦11⟧
import random
import time
from contextlib import contextmanager
⟦11⟧
⟦07⟧
import metrics⟦07⟧
from telemetry import tracer⟦11⟧

MODEL = "demo-mini"                       # a pretend model, so no key and no money
PRICE_PER_1000 = {"input": 0.00015, "output": 0.0006}   # made-up prices for the lesson⟦07⟧
# Private data: question and answer text is NOT put into traces unless you ask for it⟦11⟧
CAPTURE_TEXT = os.getenv("CAPTURE_TEXT", "false") == "true"⟦11⟧


class ModelError(Exception):
    pass


def model_call(purpose, prompt, answer, delay=None, fail=False):
    """The pretend model. It waits and returns the answer it was given."""
    time.sleep(delay if delay is not None else random.uniform(0.2, 0.7))⟦-07⟧
    if fail:⟦-07⟧
        raise ModelError("The model is overloaded (pretend)")⟦-07⟧
    started = time.perf_counter()⟦07-11⟧
    outcome = "error"⟦07-11⟧
    try:⟦07-11⟧
        time.sleep(delay if delay is not None else random.uniform(0.2, 0.7))⟦07-11⟧
        if fail:⟦07-11⟧
            raise ModelError("The model is overloaded (pretend)")⟦07-11⟧
        outcome = "ok"⟦07-11⟧
    finally:⟦07-11⟧
        metrics.MODEL_CALLS.labels(purpose, MODEL, outcome).inc()⟦07-11⟧
        metrics.MODEL_SECONDS.labels(purpose).observe(time.perf_counter() - started)⟦07-11⟧
⟦07-11⟧
    used = {"input": 200 + len(prompt) // 4 + random.randint(0, 80), "output": 20 + len(answer) // 4}⟦07-11⟧
    for direction, count in used.items():⟦07-11⟧
        metrics.TOKENS.labels(purpose, direction).inc(count)⟦07-11⟧
        metrics.COST.labels(purpose).inc(count / 1000 * PRICE_PER_1000[direction])⟦07-11⟧
    return answer⟦-11⟧
    with tracer.start_as_current_span(f"chat {MODEL}") as span:⟦11⟧
        span.set_attribute("gen_ai.operation.name", "chat")⟦11⟧
        span.set_attribute("gen_ai.request.model", MODEL)⟦11⟧
        span.set_attribute("assistant.purpose", purpose)⟦11⟧
        started = time.perf_counter()⟦11⟧
        outcome = "error"⟦11⟧
        try:⟦11⟧
            time.sleep(delay if delay is not None else random.uniform(0.2, 0.7))⟦11⟧
            if fail:⟦11⟧
                raise ModelError("The model is overloaded (pretend)")⟦11⟧
            outcome = "ok"⟦11⟧
        finally:⟦11⟧
            metrics.MODEL_CALLS.labels(purpose, MODEL, outcome).inc()⟦11⟧
            metrics.MODEL_SECONDS.labels(purpose).observe(time.perf_counter() - started)⟦11⟧
⟦11⟧
        used = {"input": 200 + len(prompt) // 4 + random.randint(0, 80), "output": 20 + len(answer) // 4}⟦11⟧
        for direction, count in used.items():⟦11⟧
            span.set_attribute(f"gen_ai.usage.{direction}_tokens", count)⟦11⟧
            metrics.TOKENS.labels(purpose, direction).inc(count)⟦11⟧
            metrics.COST.labels(purpose).inc(count / 1000 * PRICE_PER_1000[direction])⟦11⟧
        if CAPTURE_TEXT:⟦11⟧
            span.set_attribute("assistant.prompt", prompt)⟦11⟧
            span.set_attribute("assistant.answer", answer)⟦11⟧
        return answer⟦11⟧


@contextmanager
def tool_call(name):
    """Everything a tool does passes through here."""
    yield⟦-07⟧
    outcome = "error"⟦07-11⟧
    try:⟦07-11⟧
        yield⟦07-11⟧
        outcome = "ok"⟦07-11⟧
    finally:⟦07-11⟧
        metrics.TOOL_CALLS.labels(name, outcome).inc()⟦07-11⟧
    with tracer.start_as_current_span(f"execute_tool {name}") as span:⟦11⟧
        span.set_attribute("gen_ai.operation.name", "execute_tool")⟦11⟧
        span.set_attribute("gen_ai.tool.name", name)⟦11⟧
        outcome = "error"⟦11⟧
        try:⟦11⟧
            yield span⟦11⟧
            outcome = "ok"⟦11⟧
        finally:⟦11⟧
            metrics.TOOL_CALLS.labels(name, outcome).inc()⟦11⟧
