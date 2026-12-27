"""The pretend AI model, and the wrapper around each tool."""
import random
import time
from contextlib import contextmanager

import metrics

MODEL = "demo-mini"                       # a pretend model, so no key and no money
PRICE_PER_1000 = {"input": 0.00015, "output": 0.0006}   # made-up prices for the lesson


class ModelError(Exception):
    pass


def model_call(purpose, prompt, answer, delay=None, fail=False):
    """The pretend model. It waits and returns the answer it was given."""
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
        metrics.TOKENS.labels(purpose, direction).inc(count)
        metrics.COST.labels(purpose).inc(count / 1000 * PRICE_PER_1000[direction])
    return answer


@contextmanager
def tool_call(name):
    """Everything a tool does passes through here."""
    outcome = "error"
    try:
        yield
        outcome = "ok"
    finally:
        metrics.TOOL_CALLS.labels(name, outcome).inc()
