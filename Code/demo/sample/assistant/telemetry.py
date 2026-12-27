"""Traces: how this program sends them to Tempo, and the two kinds of step we add ourselves."""
import os
import random
import time
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ParentBased, TraceIdRatioBased

import metrics

MODEL = "demo-mini"                       # a pretend model, so no key and no money
PRICE_PER_1000 = {"input": 0.00015, "output": 0.0006}   # made-up prices for the lesson
# Private data: question and answer text is NOT put into traces unless you ask for it
CAPTURE_TEXT = os.getenv("CAPTURE_TEXT", "false") == "true"

tracer = trace.get_tracer("assistant")


def setup_tracing(app):
    provider = TracerProvider(
        resource=Resource.create({"service.name": "assistant"}),          # the name you see in Grafana
        sampler=ParentBased(TraceIdRatioBased(float(os.getenv("TRACING_SAMPLING", "1.0")))),
    )
    endpoint = os.getenv("OTLP_TRACES_ENDPOINT", "http://127.0.0.1:4318/v1/traces")
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint), schedule_delay_millis=1000))
    trace.set_tracer_provider(provider)
    # Ready-made: one span for each request that comes in...
    FastAPIInstrumentor.instrument_app(app, excluded_urls="metrics,health", exclude_spans=["receive", "send"])
    # ...and one for each call that goes out. It also adds the "traceparent" header.
    HTTPXClientInstrumentor().instrument()


class ModelError(Exception):
    pass


def model_call(purpose, prompt, answer, delay=None, fail=False):
    """The pretend model. It waits, counts tokens and returns the answer it was given."""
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
    """One span and one count for each tool the assistant uses."""
    with tracer.start_as_current_span(f"execute_tool {name}") as span:
        span.set_attribute("gen_ai.operation.name", "execute_tool")
        span.set_attribute("gen_ai.tool.name", name)
        outcome = "error"
        try:
            yield span
            outcome = "ok"
        finally:
            metrics.TOOL_CALLS.labels(name, outcome).inc()
