"""The diagrams, drawn as SVG. build_lessons.py saves each as .svg and .png."""

COLOURS = {"app": "#1f7a5a", "prom": "#d9531e", "tempo": "#7a3fc4", "graf": "#b97900", "you": "#3355d1"}


def box(x, y, w, h, colour, *lines):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{COLOURS[colour]}" stroke-width="3"/>'
    top = y + h / 2 - (len(lines) - 1) * 10 + 5
    for i, line in enumerate(lines):
        weight = "700" if i == 0 else "400"
        out += f'<text x="{x + w / 2}" y="{top + i * 20}" text-anchor="middle" font-weight="{weight}">{line}</text>'
    return out


def arrow(path, label="", x=0, y=0, kind=None):
    colour = COLOURS[kind] if kind else "#5b6478"
    dash = ' stroke-dasharray="7 4"' if kind == "tempo" else ""
    out = f'<path d="{path}" stroke="{colour}" stroke-width="2"{dash} fill="none" marker-end="url(#tip)"/>'
    if label:
        out += f'<text x="{x}" y="{y}" text-anchor="middle" fill="#5b6478" font-size="13">{label}</text>'
    return out


def svg(width, height, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            'font-family="Segoe UI, sans-serif" font-size="15" fill="#1d2433">'
            '<defs><marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
            f'<path d="M0 0L10 5L0 10z" fill="#5b6478"/></marker></defs><rect width="100%" height="100%" fill="#fff"/>{body}</svg>')


DIAGRAMS = {
    "architecture": svg(960, 470,
        box(20, 30, 180, 70, "you", "Your browser", "shop page") +
        box(330, 30, 230, 80, "app", "AI assistant (Python)", "port 8000", "/chat  /metrics") +
        box(330, 220, 230, 80, "app", "Order service (Java)", "port 8081", "/actuator/prometheus") +
        box(20, 220, 180, 80, "app", "Practice meter", "port 8010", "/metrics") +
        box(720, 30, 220, 80, "prom", "Prometheus", "port 9090", "keeps numbers") +
        box(720, 220, 220, 80, "tempo", "Tempo", "4318 in, 3200 out", "keeps traces") +
        box(720, 370, 220, 70, "graf", "Grafana", "port 3000: screens") +
        arrow("M200 65H326", "questions", 262, 56) +
        arrow("M200 90L326 235", "shop buttons", 236, 175) +
        arrow("M420 110V216", "asks for data", 372, 168) +
        arrow("M480 216V114", "review to check", 540, 168) +
        arrow("M720 55H564", "reads /metrics", 642, 46, "prom") +
        arrow("M720 85L564 235", kind="prom") +
        arrow("M730 105C560 190 360 190 204 240", kind="prom") +
        arrow("M560 95L716 240", kind="tempo") +
        arrow("M560 275H716", kind="tempo") +
        '<path d="M20 400H70" stroke="#d9531e" stroke-width="2"/><text x="80" y="405" font-size="13">Prometheus reads metrics</text>'
        '<path d="M20 430H70" stroke="#7a3fc4" stroke-width="2" stroke-dasharray="7 4"/><text x="80" y="435" font-size="13">programs send traces</text>' +
        arrow("M830 370V304", "asks", 855, 342) +
        arrow("M940 395C956 300 956 180 940 80")),
    "journey": svg(960, 250,
        box(10, 90, 150, 70, "you", "1. Question", "Where is my order?") +
        box(200, 90, 150, 70, "app", "2. Guardrail", "is it safe?") +
        box(390, 90, 150, 70, "app", "3. Model", "choose a tool") +
        box(580, 90, 170, 70, "app", "4. Tool", "ask order service") +
        box(790, 90, 160, 70, "app", "5. Model", "write answer") +
        arrow("M160 125H196") + arrow("M350 125H386") + arrow("M540 125H576") + arrow("M750 125H786") +
        '<text x="480" y="40" text-anchor="middle">Each step is one bar (span) in the trace, and each one is counted.</text>'
        '<text x="480" y="215" text-anchor="middle" fill="#5b6478">The AI model is pretend: it waits, counts tokens and returns a fixed answer.</text>'),
    "order-service": svg(900, 300,
        box(20, 110, 170, 80, "you", "curl or browser", "HTTP request") +
        box(300, 30, 300, 240, "app", "Order service :8081", "", "GET  /orders/{id}", "GET  /products?q=", "GET  /wallet",
            "POST /refunds", "POST /checkout") +
        box(700, 110, 180, 80, "app", "H2 database", "in memory") +
        arrow("M190 150H296", "calls", 243, 140) + arrow("M600 150H696", "SQL", 648, 140)),
}
