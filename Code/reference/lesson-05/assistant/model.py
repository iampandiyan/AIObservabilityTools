"""The pretend AI model, and the wrapper around each tool."""
import random
import time
from contextlib import contextmanager

MODEL = "demo-mini"                       # a pretend model, so no key and no money


class ModelError(Exception):
    pass


def model_call(purpose, prompt, answer, delay=None, fail=False):
    """The pretend model. It waits and returns the answer it was given."""
    time.sleep(delay if delay is not None else random.uniform(0.2, 0.7))
    if fail:
        raise ModelError("The model is overloaded (pretend)")
    return answer


@contextmanager
def tool_call(name):
    """Everything a tool does passes through here."""
    yield
