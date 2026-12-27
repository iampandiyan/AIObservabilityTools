"""Writes the six dashboard files in config/grafana/dashboards. Edit a query here, run it, reload Grafana."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "config" / "grafana" / "dashboards"
PROM = {"type": "prometheus", "uid": "prometheus"}


def panel(title, queries, unit="short", kind="timeseries"):
    """queries: a list of (PromQL, name shown in the legend)."""
    return {"title": title, "type": kind, "datasource": PROM,
            "fieldConfig": {"defaults": {"unit": unit}, "overrides": []},
            "targets": [{"refId": chr(65 + i), "expr": q, "legendFormat": legend, "datasource": PROM}
                        for i, (q, legend) in enumerate(queries)]}


def stat(title, query, unit="short"):
    return panel(title, [(query, "")], unit, "stat")


def p95(metric, by):
    return f"histogram_quantile(0.95, sum by (le, {by}) (rate({metric}_bucket[1m])))"


def total(metric, where=""):
    return f"round(sum(increase({metric}{where}[$__range])))"


def dashboard(uid, title, stats, charts):
    panels = []
    for i, p in enumerate(stats):
        p["gridPos"] = {"x": i * (24 // len(stats)), "y": 0, "w": 24 // len(stats), "h": 4}
        panels.append(p)
    for i, p in enumerate(charts):
        p["gridPos"] = {"x": (i % 2) * 12, "y": 4 + (i // 2) * 8, "w": 12, "h": 8}
        panels.append(p)
    for i, p in enumerate(panels, 1):
        p["id"] = i
    body = {"uid": uid, "title": title, "schemaVersion": 39, "refresh": "5s",
            "time": {"from": "now-15m", "to": "now"}, "panels": panels}
    (OUT / f"{uid}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8", newline="\n")


OUT.mkdir(parents=True, exist_ok=True)
dashboard("support", "Support assistant",
    [stat("Questions", total("assistant_questions_total")),
     stat("Errors", total("assistant_questions_total", '{outcome="error"}')),
     stat("Blocked", total("assistant_guardrail_total", '{action="blocked"}')),
     stat("Could not answer", total("assistant_questions_total", '{outcome="no_answer"}'))],
    [panel("Questions per second, by topic", [("sum by (topic) (rate(assistant_questions_total[1m]))", "{{topic}}")], "reqps"),
     panel("Answers by outcome", [("sum by (outcome) (rate(assistant_questions_total[1m]))", "{{outcome}}")], "reqps"),
     panel("Answer time, p95", [(p95("assistant_answer_seconds", "topic"), "{{topic}}")], "s"),
     panel("Tools used", [("sum by (tool, outcome) (rate(assistant_tool_calls_total[1m]))", "{{tool}} {{outcome}}")], "reqps")])
dashboard("ai-calls", "AI calls and cost",
    [stat("Model calls", total("assistant_model_calls_total")),
     stat("Tokens", total("assistant_tokens_total")),
     stat("Cost (made-up prices)", "sum(increase(assistant_cost_usd_total[$__range]))", "currencyUSD"),
     stat("Failed calls", total("assistant_model_calls_total", '{outcome="error"}'))],
    [panel("Model calls per second", [("sum by (purpose, outcome) (rate(assistant_model_calls_total[1m]))", "{{purpose}} {{outcome}}")], "reqps"),
     panel("Model call time, p95", [(p95("assistant_model_seconds", "purpose"), "{{purpose}}")], "s"),
     panel("Tokens per second", [("sum by (direction) (rate(assistant_tokens_total[1m]))", "{{direction}}")]),
     panel("Cost per hour at this speed", [("sum by (purpose) (rate(assistant_cost_usd_total[5m])) * 3600", "{{purpose}}")], "currencyUSD")])
dashboard("pipeline", "AI pipeline: review checks",
    [stat("Reviews checked", total("shop_messages_total", '{outcome="checked"}')),
     stat("Failed", total("shop_messages_total", '{outcome="failed"}') + " or vector(0)"),
     stat("Waiting now", "shop_queue_size")],
    [panel("Queue size", [("shop_queue_size", "waiting")]),
     panel("Reviews handled per second", [("sum by (outcome) (rate(shop_messages_total[1m]))", "{{outcome}}")], "reqps"),
     panel("Review check time, p95", [(p95("assistant_model_seconds", "purpose").replace("_bucket[", '_bucket{purpose="review_check"}['), "model")], "s")])
dashboard("checkout", "Checkout and events",
    [stat("Orders placed", total("shop_checkouts_total", '{result="success"}')),
     stat("Out of stock", total("shop_checkouts_total", '{result="out_of_stock"}')),
     stat("Payment failed", total("shop_checkouts_total", '{result="payment_failed"}')),
     stat("Refunds", total("shop_refunds_total"))],
    [panel("Checkouts by result", [("sum by (result) (rate(shop_checkouts_total[1m]))", "{{result}}")], "reqps"),
     panel("Payment time, p95", [(p95("shop_payment_seconds", "application"), "payment")], "s")])
web = 'http_server_requests_seconds_count{uri!~"/actuator.*"}'
dashboard("services", "Services",
    [stat("Programs up", 'sum(up{job=~"assistant|order-service"})'),
     stat("Java memory used", 'sum(jvm_memory_used_bytes{area="heap"})', "bytes")],
    [panel("Java requests per second, by address", [(f"sum by (uri) (rate({web}[1m]))", "{{uri}}")], "reqps"),
     panel("Java refused or failed, by status", [('sum by (status) (rate(http_server_requests_seconds_count{status=~"4..|5.."}[1m]))', "{{status}}")], "reqps"),
     panel("Java request time, p95", [(p95("http_server_requests_seconds", "uri").replace("_bucket[", '_bucket{uri!~"/actuator.*"}['), "{{uri}}")], "s"),
     panel("Is it up? 1 = yes", [("up", "{{job}}")])])
dashboard("database-queue", "Database and queue",
    [stat("Database connections", "hikaricp_connections"), stat("In use now", "hikaricp_connections_active"),
     stat("Messages waiting", "shop_queue_size")],
    [panel("Database connections in use", [("hikaricp_connections_active", "active"), ("hikaricp_connections_pending", "waiting for one")]),
     panel("Time a connection is held", [("rate(hikaricp_connections_usage_seconds_sum[1m]) / rate(hikaricp_connections_usage_seconds_count[1m])", "average")], "s"),
     panel("Queue size", [("shop_queue_size", "waiting")])])
