"""Traces: how this program sends them to Tempo."""
import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ParentBased, TraceIdRatioBased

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
