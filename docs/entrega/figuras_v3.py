"""Figuras SVG del informe V3 (arquitectura, flujo, ingesta, despliegue, trazas, E1).

Genera cadenas SVG sin dependencias. Las usa build_informe_v3.py.
Paleta del design system: rojo FF0001, negro 020202, tiza F1F1EF, turquesa 01BCBA.
"""
from __future__ import annotations

from html import escape

RED, BLACK, TIZA, TEAL, MUTED, WHITE, LINE = "#FF0001", "#020202", "#F1F1EF", "#01BCBA", "#666660", "#FFFFFF", "#CFCFCB"
DARKTEAL = "#007F7D"


def _t(x, y, lines, size=11, color=BLACK, bold=False, anchor="middle", lh=None):
    lh = lh or size * 1.25
    if isinstance(lines, str):
        lines = [lines]
    out = []
    for i, ln in enumerate(lines):
        out.append(
            f'<text x="{x}" y="{y + i * lh:.1f}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(ln)}</text>'
        )
    return "".join(out)


def box(x, y, w, h, lines, fill=WHITE, stroke=BLACK, color=BLACK, size=11, bold_first=False, dash=False, rx=4, sw=1.2):
    if isinstance(lines, str):
        lines = [lines]
    lh = size * 1.25
    total = lh * len(lines)
    y0 = y + (h - total) / 2 + size * 0.95
    d = ' stroke-dasharray="4 3"' if dash else ""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
    for i, ln in enumerate(lines):
        s += _t(x + w / 2, y0 + i * lh, ln, size=size, color=color, bold=(bold_first and i == 0))
    return s


def diamond(cx, cy, w, h, lines, fill=TIZA, stroke=BLACK, size=11):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    s = f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
    if isinstance(lines, str):
        lines = [lines]
    lh = size * 1.25
    y0 = cy - lh * len(lines) / 2 + size * 0.95
    for i, ln in enumerate(lines):
        s += _t(cx, y0 + i * lh, ln, size=size, bold=True)
    return s


def arrow(path, color=BLACK, dash=False, label=None, lx=0, ly=0, lanchor="middle", lcolor=None):
    d = ' stroke-dasharray="4 3"' if dash else ""
    s = f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.4"{d} marker-end="url(#ah-{color[1:]})"/>'
    if label:
        s += _t(lx, ly, label, size=9.5, color=lcolor or color, bold=True, anchor=lanchor)
    return s


def defs():
    ms = ""
    for c in (BLACK, RED, TEAL, MUTED, DARKTEAL):
        ms += (
            f'<marker id="ah-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        )
    return f"<defs>{ms}</defs>"


def svg(w, h, body, label):
    return (
        f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(label)}" '
        f'style="width:100%;height:auto;font-family:\'DM Sans\',\'Segoe UI\',Arial,sans-serif">{defs()}{body}</svg>'
    )


# ---------------------------------------------------------------------------------
def fig_arquitectura() -> str:
    b = ""
    # Fila 1: usuario y UI
    b += box(10, 8, 96, 40, ["Usuario"], fill=BLACK, color=WHITE, stroke=BLACK, bold_first=True)
    b += box(150, 8, 300, 40, ["Streamlit · agro_rag_ui", "proceso aparte, cliente HTTP propio"], fill=WHITE, bold_first=True)
    b += arrow("M106,28 H148")
    b += box(490, 8, 180, 40, ["No importa agentes, índices", "ni SDK de modelos"], fill=TIZA, stroke=LINE, color=MUTED, size=9.5)
    b += arrow("M300,48 V80", label="HTTP/JSON + X-API-Key", lx=308, ly=68, lanchor="start")
    # Fila 2: API
    b += f'<rect x="10" y="80" width="660" height="58" rx="5" fill="{TIZA}" stroke="{BLACK}" stroke-width="1.2"/>'
    b += _t(22, 98, "API · FastAPI (agro_rag.api)", size=11.5, bold=True, anchor="start")
    chips = ["Autenticación", "Esquema y tamaño", "2 activas · 429", "Errores tipados", "Health checks"]
    x = 22
    for c in chips:
        w = 6.4 * len(c) + 16
        b += box(x, 108, w, 22, c, fill=WHITE, stroke=LINE, size=9.5)
        x += w + 8
    b += arrow("M300,138 V158")
    # Fila 3: dominio + aplicación
    b += f'<rect x="10" y="158" width="660" height="150" rx="5" fill="{WHITE}" stroke="{BLACK}" stroke-width="1.2"/>'
    b += _t(22, 176, "Aplicación (agro_rag.application) y dominio (agro_rag.domain)", size=11.5, bold=True, anchor="start")
    b += box(22, 188, 150, 110, ["Dominio", "Evidencia, cita,", "estados y reglas puras", "(sin frameworks)"], fill=TIZA, stroke=LINE, bold_first=True, size=10)
    b += box(184, 188, 148, 52, ["Investigador", "claims + evidence_ids"], fill=RED, stroke=RED, color=WHITE, bold_first=True, size=10)
    b += box(344, 188, 148, 52, ["Verificador", "aprueba / revisa / aclara"], fill=BLACK, stroke=BLACK, color=WHITE, bold_first=True, size=10)
    b += arrow("M332,214 H342", color=TEAL)
    b += box(504, 188, 154, 52, ["Presupuesto por consulta", "6 llamadas · 4 búsquedas", "12.000 tokens · 60 s"], fill=WHITE, size=9.5, bold_first=True)
    b += box(184, 248, 474, 50, ["Puertos (Protocol): retrieval · generador · auditoría · trazas · reloj", "El caso de uso solo conoce estos contratos, nunca un proveedor concreto"], fill=WHITE, stroke=TEAL, bold_first=True, size=10)
    b += arrow("M300,308 V328", color=TEAL, label="implementan los puertos", lx=308, ly=322, lanchor="start", lcolor=DARKTEAL)
    # Fila 4: infraestructura
    b += f'<rect x="10" y="328" width="660" height="108" rx="5" fill="{TIZA}" stroke="{BLACK}" stroke-width="1.2"/>'
    b += _t(22, 346, "Infraestructura (agro_rag.infrastructure): adaptadores intercambiables", size=11.5, bold=True, anchor="start")
    items = [("Catálogo", "SQLite versionado"), ("BM25", "léxico, default"), ("Vector", "E5 + Pinecone"), ("Reranker", "bge-v2-m3"),
             ("Generación", "OpenAI · Ollama"), ("Auditoría", "JSON redactado"), ("Trazas", "OpenTelemetry")]
    for i, (h, s) in enumerate(items):
        col = DARKTEAL if h == "Trazas" else BLACK
        b += box(20 + i * 92.3, 358, 86, 66, [h, s], fill=WHITE, stroke=(TEAL if h == "Trazas" else BLACK), color=col, bold_first=True, size=9.5, sw=(2 if h == "Trazas" else 1.2))
    # Bootstrap
    b += box(10, 448, 660, 36, ["bootstrap · único punto de ensamblado: settings, inyección de adaptadores y ciclo de vida de modelos"], fill=BLACK, color=WHITE, size=10.5, bold_first=True)
    return svg(680, 492, b, "Arquitectura por capas de AgroRAG")


# ---------------------------------------------------------------------------------
def fig_flujo() -> str:
    b = ""
    b += box(190, 8, 240, 34, ["POST /v1/query"], fill=BLACK, color=WHITE, bold_first=True)
    b += arrow("M310,42 V58")
    b += box(190, 58, 240, 42, ["Validación", "API key · esquema · tamaño · concurrencia"], size=10, bold_first=True)
    b += arrow("M310,100 V118")
    b += diamond(310, 150, 210, 62, ["¿Contexto", "suficiente?"], size=10.5)
    b += arrow("M415,150 H470", label="no", lx=442, ly=143)
    b += box(470, 128, 200, 44, ["needs_clarification", "sin llamar al modelo"], fill=TIZA, bold_first=True, size=10)
    b += arrow("M310,181 V204", label="sí", lx=318, ly=197, lanchor="start")
    b += box(190, 204, 240, 44, ["Recuperación", "caché → BM25 / vector / RRF / reranker"], size=10, bold_first=True)
    b += arrow("M310,248 V268")
    b += box(190, 268, 240, 44, ["Agente investigador", "redacta claims con evidence_ids"], fill=RED, stroke=RED, color=WHITE, size=10, bold_first=True)
    b += arrow("M310,312 V332")
    b += box(190, 332, 240, 44, ["Agente verificador", "contrasta cada ID y su soporte"], fill=BLACK, stroke=BLACK, color=WHITE, size=10, bold_first=True)
    b += arrow("M310,376 V396")
    b += diamond(310, 432, 230, 72, ["Decisión del", "verificador"], size=10.5)
    # revise loop
    b += arrow("M195,432 H150 V290 H188", color=RED, label="revise", lx=146, ly=398, lanchor="end", lcolor=RED)
    b += _t(146, 411, "(máx. 1 vez)", size=9, color=RED, anchor="end")
    # approve
    b += arrow("M310,468 V484", label="approve", lx=318, ly=480, lanchor="start")
    b += box(190, 484, 240, 40, ["answered", "claims + fuente, página y pasaje"], fill=TEAL, stroke=TEAL, color=BLACK, size=10, bold_first=True)
    # clarify / abstain
    b += arrow("M425,432 H446 V415 H496", label="clarify", lx=452, ly=410, lanchor="start")
    b += box(498, 398, 172, 34, ["needs_clarification"], fill=TIZA, bold_first=True, size=10)
    b += arrow("M446,432 V455 H496", label="abstain", lx=452, ly=450, lanchor="start")
    b += box(498, 438, 172, 34, ["insufficient_evidence"], fill=TIZA, bold_first=True, size=10)
    # errores
    b += box(470, 204, 200, 108, ["Fallos operativos", "proveedor caído, timeout,", "contrato inválido o presupuesto", "agotado → error HTTP tipado.", "Nunca se presentan como", "respuesta agronómica."], fill=WHITE, stroke=RED, dash=True, size=9.5, bold_first=True)
    # spans OTel
    for (yy, name) in ((204, "retrieval"), (268, "researcher"), (332, "verifier")):
        b += f'<rect x="10" y="{yy + 8}" width="104" height="28" rx="14" fill="{WHITE}" stroke="{TEAL}" stroke-width="1.6"/>'
        b += _t(62, yy + 26, f"span {name}", size=9.5, color=DARKTEAL, bold=True)
        b += arrow(f"M114,{yy + 22} H188", color=TEAL, dash=True)
    b += _t(10, 196, "OpenTelemetry (opcional):", size=9.5, color=DARKTEAL, bold=True, anchor="start")
    b += _t(10, 108, "Raíz del trace: POST /v1/query", size=9.5, color=DARKTEAL, bold=True, anchor="start")
    b += _t(10, 120, "(solo estado HTTP)", size=9, color=MUTED, anchor="start")
    return svg(680, 534, b, "Flujo de una consulta con los dos agentes")


# ---------------------------------------------------------------------------------
def fig_ingesta() -> str:
    steps = [("Fuentes", "5 PDF · SHA-256"), ("Extracción", "por página,\nsin OCR"), ("Revisión", "tablas y\nnormalización"),
             ("Fragmentos", "27, con página\nfísica e impresa"), ("Catálogo", "SQLite + BM25\ninmutable"), ("Vectores", "E5 → Pinecone\nnamespace nuevo"),
             ("Activación", "verificación y\nmanifiesto")]
    b = ""
    w = 84
    for i, (h, s) in enumerate(steps):
        x = 4 + i * 96.5
        fill = BLACK if i in (0, 6) else (RED if i in (3, 4) else WHITE)
        col = WHITE if fill != WHITE else BLACK
        b += box(x, 8, w, 66, [h] + s.split("\n"), fill=fill, stroke=BLACK if fill == WHITE else fill, color=col, bold_first=True, size=9)
        if i < len(steps) - 1:
            b += arrow(f"M{x + w},41 H{x + 96.5}")
    b += _t(340, 96, "Una ingesta fallida conserva el corpus activo anterior. Nada se reindexa durante una consulta.", size=10, color=MUTED)
    return svg(680, 106, b, "Pipeline de ingesta offline")


# ---------------------------------------------------------------------------------
def fig_despliegue() -> str:
    b = ""
    b += box(4, 52, 74, 40, ["Usuario"], fill=BLACK, color=WHITE, bold_first=True)
    b += arrow("M78,72 H128", label="HTTPS", lx=103, ly=65)
    b += f'<rect x="124" y="8" width="552" height="168" rx="6" fill="none" stroke="{MUTED}" stroke-dasharray="5 4"/>'
    b += _t(134, 24, "Host único · Docker Compose · contenedores no root, filesystems de solo lectura", size=10, color=MUTED, anchor="start", bold=True)
    b += box(134, 44, 96, 56, ["Gateway", "Caddy · TLS", "autenticación"], fill=RED, stroke=RED, color=WHITE, bold_first=True, size=10)
    b += arrow("M230,72 H266")
    b += box(266, 44, 92, 56, ["UI", "Streamlit"], bold_first=True, size=10)
    b += arrow("M358,72 H404", label="HTTP", lx=381, ly=65, lanchor="middle")
    b += box(404, 44, 92, 56, ["API", "FastAPI"], bold_first=True, size=10)
    b += arrow("M496,72 H530")
    b += box(530, 44, 138, 56, ["Catálogo (volumen)", "montado solo lectura"], fill=TIZA, bold_first=True, size=10)
    b += box(404, 118, 92, 44, ["Preflight", "valida host y digests"], fill=WHITE, stroke=TEAL, color=DARKTEAL, bold_first=True, size=9, dash=True)
    b += arrow("M450,118 V100", color=TEAL, dash=True)
    b += box(530, 118, 138, 44, ["catalogue-admin", "única escritura, a pedido"], fill=WHITE, bold_first=True, size=9.5)
    b += arrow("M599,118 V100")
    b += box(134, 118, 224, 44, ["Garak (job aparte, release)", "→ gateway por HTTPS"], fill=WHITE, stroke=MUTED, color=MUTED, dash=True, bold_first=True, size=9.5)
    b += box(134, 181, 252, 40, ["Demo local de observabilidad", "API · OTLP/HTTP · Grafana LGTM"], fill=WHITE, stroke=TEAL, color=DARKTEAL, dash=True, bold_first=True, size=9.5)
    b += box(404, 186, 264, 30, ["Proveedores externos opcionales: OpenAI · Pinecone"], fill=WHITE, stroke=MUTED, color=MUTED, dash=True, size=9.5)
    b += arrow("M450,162 V186", color=MUTED, dash=True)
    return svg(680, 224, b, "Despliegue V2 con Docker Compose")


# ---------------------------------------------------------------------------------
TRACE_ID = "cbe9f20548646031f3dd8ed620ce2fb8"
# Inicios relativos y duraciones en milisegundos, extraídos de Tempo el 23/11/2026.
TRACE_ROWS = (
    ("POST /v1/query", 0.0, 4142.0981, "4,14 s"),
    ("retrieval", 3.871541, 1.064212, "1,06 ms"),
    ("researcher", 5.203611, 2890.78731, "2,89 s"),
    ("verifier", 2896.324901, 1239.719111, "1,24 s"),
)


def fig_trazas() -> str:
    b = ""
    x0, wfull = 150, 425
    total_ms = TRACE_ROWS[0][2]
    for i, ((name, start_ms, duration_ms, duration), col) in enumerate(
        zip(TRACE_ROWS, (BLACK, TEAL, RED, BLACK), strict=True)
    ):
        y = 12 + i * 34
        b += _t(x0 - 10, y + 15, name, size=10.5, bold=True, anchor="end")
        x = x0 + start_ms / total_ms * wfull
        width = max(2, duration_ms / total_ms * wfull)
        b += f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="22" rx="1" fill="{col}"/>'
        b += _t(589, y + 15, duration, size=10, color=MUTED, anchor="start")
    b += _t(x0, 160, "Tiempos de una consulta. El marcador de recuperación se amplía para que sea visible.", size=9.5, color=MUTED, anchor="start")
    b += _t(x0, 173, "Fuente: Tempo, tablero AgroRAG local. Los cuatro spans comparten un identificador.", size=9.5, color=MUTED, anchor="start")
    return svg(680, 182, b, "Duración por etapa de una traza real de AgroRAG")


# ---------------------------------------------------------------------------------
def fig_e1() -> str:
    import math

    data = [("BM25", 0.7361, 0.24), ("Vector", 0.7909, 252.65), ("Hybrid RRF", 0.7951, 215.98), ("Hybrid + reranker", 0.9259, 47012.4)]
    b = ""
    x0, wmax = 150, 400
    lo, hi = math.log10(0.1), math.log10(100000)
    b += _t(x0, 14, "Latencia p95 de recuperación, escala logarítmica (ms)", size=10, bold=True, anchor="start")
    for tick in (0.1, 1, 10, 100, 1000, 10000, 100000):
        xx = x0 + (math.log10(tick) - lo) / (hi - lo) * wmax
        b += f'<line x1="{xx:.1f}" y1="24" x2="{xx:.1f}" y2="170" stroke="{LINE}" stroke-width="0.8"/>'
        lab = f"{tick:g}" if tick < 1000 else f"{int(tick / 1000)} k"
        b += _t(xx, 182, lab, size=8.5, color=MUTED)
    for i, (n, mrr, p95) in enumerate(data):
        y = 34 + i * 34
        w = (math.log10(p95) - lo) / (hi - lo) * wmax
        col = RED if n.endswith("reranker") else BLACK
        b += _t(x0 - 10, y + 15, n, size=10.5, bold=True, anchor="end")
        b += f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="22" rx="3" fill="{col}"/>'
        txt = f"{p95:,.2f} ms".replace(",", " ")
        b += _t(x0 + w + 8, y + 15, f"{txt} · MRR {mrr:.4f}".replace(".", ","), size=9.5, anchor="start", color=col)
    return svg(680, 192, b, "E1: latencia p95 y MRR por modo de recuperación")
