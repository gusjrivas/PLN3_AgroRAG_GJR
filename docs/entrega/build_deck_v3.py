"""Genera la presentación V3 de 15 minutos de AgroRAG (.pptx) para la cátedra PLN III.

Dependencia de uso único, fuera de pyproject: pip install python-pptx
Uso: python docs/entrega/build_deck_v3.py output/presentations/agro-rag-presentacion_V3.pptx

Diagramas con formas nativas (editables). Cifras desde docs/report.md y docs/evidence.
El guion completo está en docs/entrega/guion-presentacion_V3.md y los tiempos en las notas.
"""
from __future__ import annotations

import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from figuras_v3 import TRACE_ID, TRACE_ROWS

FONT = "Calibri"
RED, BORDO, TEAL, DTEAL = "FF0001", "9F0000", "01BCBA", "007F7D"
BLACK, MUTED, TIZA, WHITE, LINE = "020202", "666660", "F1F1EF", "FFFFFF", "D6D6D2"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
BLANK = prs.slide_layouts[6]
_n = {"i": 0}


def rgb(h):
    return RGBColor.from_string(h)


def new(color=WHITE):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(color)
    _n["i"] += 1
    return s


def rect(s, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1.0, dash=False):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(lw)
        if dash:
            sh.line.dash_style = 4
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def text(s, x, y, w, h, paras, size=14, color=BLACK, bold=False, align="l", anchor="t", line=1.05, after=0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    paras = paras if isinstance(paras, list) else [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = line
        p.space_after = Pt(after)
        for t, o in ([(para, {})] if isinstance(para, str) else para):
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", False)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def node(s, x, y, w, h, title, sub=None, fill=WHITE, line=BLACK, color=BLACK, size=11, dash=False, lw=1.25):
    rect(s, x, y, w, h, fill, line, MSO_SHAPE.ROUNDED_RECTANGLE, lw, dash).adjustments[0] = 0.08
    paras = [[(title, {"bold": True, "size": size})]]
    if sub:
        for ln in sub if isinstance(sub, list) else [sub]:
            paras.append([(ln, {"size": size - 1.5})])
    text(s, x + 0.05, y, w - 0.1, h, paras, color=color, align="c", anchor="m", line=1.0)


def arrow(s, x1, y1, x2, y2, color=BLACK, w=1.5, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if dash:
        c.line.dash_style = 4
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return c


def title(s, parts, dark=False, y=0.34):
    col = WHITE if dark else BLACK
    text(s, 0.55, y, 8.9, 0.8, [[(t, {"bold": b}) for t, b in parts]], size=25, color=col, line=0.95, anchor="b")
    rect(s, 0.55, y + 0.86, 1.0, 0.045, RED)


def footer(s, dark=False):
    text(s, 7.6, 5.28, 1.85, 0.22, f"AgroRAG · {_n['i']:02d}", size=9, color="BBBBBB" if dark else MUTED, bold=True, align="r")


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t


def lead(s, t, y=1.38):
    text(s, 0.55, y, 8.9, 0.4, t, size=14, color=DTEAL, bold=True)


def stat(s, x, y, w, num, label, color=RED, size=34):
    text(s, x, y, w, 0.6, num, size=size, color=color, bold=True)
    text(s, x, y + 0.62, w, 0.6, label, size=11.5, color=MUTED, line=1.0)


def bullets(s, x, y, w, items, size=13, gap=6, color=BLACK):
    text(s, x, y, w, 3, [[("→  ", {"color": DTEAL, "bold": True}), (t, {})] for t in items], size=size, color=color, line=1.08, after=gap)


# 1 Portada ------------------------------------------------------------------------
s = new(RED)
text(s, 0.7, 0.6, 8.6, 0.3, "TRABAJO INTEGRADOR · PROCESAMIENTO DE LENGUAJE NATURAL III · FIUBA", size=11, color=WHITE, bold=True)
text(s, 0.7, 1.2, 8.6, 1.4, [[("Agro", {}), ("RAG", {"bold": True})]], size=76, color=WHITE, line=0.9)
text(s, 0.7, 2.85, 7.6, 1.2, "Asistente documental verificable sobre riego y estrés hídrico en tomate y lechuga", size=24, color=WHITE, line=1.05)
text(s, 0.7, 4.0, 7.6, 0.5, "Dos agentes · RAG híbrido · citas por página · observabilidad en Grafana", size=14, color=WHITE)
text(s, 0.7, 4.85, 8, 0.3, "Gustavo Julián Rivas · 23 de noviembre de 2026 · Presentación V3", size=11, color=WHITE)
notes(s, "00:00-00:30. Presentar autor y proyecto. Guion completo en guion-presentacion_V3.md.")

# 2 Qué pidió la cátedra ---------------------------------------------------------------
s = new()
title(s, [("Qué pide la consigna y ", False), ("qué entregamos", True)])
rows = [("API funcional", "FastAPI + Streamlit"), ("2 agentes dinámicos", "Investigador y verificador"),
        ("RAG con trazabilidad", "BM25, E5, RRF, reranker; cita con página"), ("Seguridad", "Acceso, validación, auditoría, Garak"),
        ("Flujo monitoreable", "Auditoría, OpenTelemetry y Grafana"), ("Costo y latencia", "Caché, presupuesto, BM25 por defecto"),
        ("Métricas modelo / agentes / RAG", "E1, E2, E3, benchmark de 60 casos"), ("Preproducción", "Capas, tests, config externa, TDD")]
for i, (a, b) in enumerate(rows):
    col, r = i % 2, i // 2
    x, y = 0.55 + col * 4.5, 1.5 + r * 0.82
    rect(s, x, y, 4.3, 0.7, TIZA)
    rect(s, x, y, 0.07, 0.7, TEAL)
    text(s, x + 0.2, y + 0.06, 4.0, 0.3, a, size=13.5, bold=True)
    text(s, x + 0.2, y + 0.37, 4.0, 0.3, b, size=11.5, color=MUTED)
text(s, 0.55, 4.85, 8.9, 0.3, "Opcionales omitidos y declarados: CNN/ViT (dominio textual) y acción final automática.", size=11, color=MUTED)
footer(s)
notes(s, "00:30-01:00. Mapa de la consigna (Clase 1, pp. 4-5 y 11). Cada ítem tiene su diapositiva; el informe tiene una tabla de cumplimiento en la sección 8.")

# 3 Problema y contexto real -------------------------------------------------------------
s = new()
title(s, [("Responder sobre riego ", False), ("solo con respaldo", True)])
lead(s, "Usuario previsto: técnico de extensión u asesor hortícola que necesita la cita exacta.")
cols = [("01", "Cita", "Cada afirmación referencia fuente, página y pasaje del catálogo activo."),
        ("02", "Aclara", "Si falta cultivo, etapa o región, pide aclaración sin llamar al modelo."),
        ("03", "Se abstiene", "Si el corpus no alcanza, responde evidencia insuficiente.")]
for i, (n, h, b) in enumerate(cols):
    x = 0.55 + i * 3.05
    text(s, x, 2.0, 2.8, 0.5, n, size=26, color=RED, bold=True)
    text(s, x, 2.55, 2.8, 0.4, h, size=17, bold=True)
    text(s, x, 2.95, 2.8, 1.1, b, size=12.5, color=MUTED, line=1.1)
rect(s, 0.55, 4.2, 8.9, 0.75, TIZA)
text(s, 0.75, 4.2, 8.5, 0.75, [[("Fuera de alcance: ", {"bold": True, "color": RED}), ("predecir riego, sensores y automatización. El sistema no prescribe litros de agua. "
     "Una respuesta fluida pero sin respaldo es peor que ninguna.", {})]], size=12, anchor="m", line=1.05)
footer(s)
notes(s, "01:00-02:00. Problema, usuario y alcance. Estados públicos: answered, needs_clarification, insufficient_evidence.")

# 4 Corpus --------------------------------------------------------------------------------
s = new()
title(s, [("27 fragmentos de ", False), ("cinco fuentes", True), (" públicas", False)])
text(s, 0.55, 1.6, 3, 1.5, "27", size=100, color=RED, bold=True, line=0.85)
text(s, 0.55, 3.35, 3.2, 0.6, "fragmentos revisados, con página física e impresa", size=12.5, color=MUTED)
srcs = [("INTA Huerta 2008", "lechuga, tomate y períodos críticos"), ("FAO 56 · 1998", "evaporación y agua disponible"),
        ("INTA Riego hortícola 2024", "programación y riego por goteo"), ("INTA Lechuga 2022", "suelo, salinidad y exceso de agua"),
        ("INTA Tomate 2020", "frecuencia, floración y cuajado")]
for i, (a, b) in enumerate(srcs):
    y = 1.6 + i * 0.58
    rect(s, 4.1, y + 0.08, 0.22, 0.22, RED, shape=MSO_SHAPE.HEXAGON)
    text(s, 4.5, y, 5, 0.55, [[(a, {"bold": True, "size": 14})], [(b, {"color": MUTED, "size": 11})]], line=1.0)
rect(s, 0.55, 4.55, 8.9, 0.5, TIZA)
text(s, 0.75, 4.55, 8.5, 0.5, "Manifiesto con hashes SHA-256 y páginas. Una descarga con hash distinto se rechaza; no se redistribuyen los PDF.", size=12, anchor="m")
footer(s)
notes(s, "02:00-02:45. Mostrar data/manifest.json. Sin OCR silencioso; ingesta fallida conserva el corpus activo.")

# 5 Arquitectura por capas -------------------------------------------------------------------
s = new()
title(s, [("Arquitectura: ", False), ("puertos y adaptadores", True)])
node(s, 0.55, 1.5, 1.1, 0.5, "Usuario", fill=BLACK, color=WHITE, line=BLACK)
arrow(s, 1.65, 1.75, 2.0, 1.75)
node(s, 2.0, 1.5, 3.2, 0.5, "Streamlit · agro_rag_ui", "solo cliente HTTP", size=11)
arrow(s, 5.2, 1.75, 5.55, 1.75, w=1.2)
text(s, 5.6, 1.55, 3.9, 0.4, "UI no importa agentes, índices ni SDK de modelos", size=10, color=MUTED, anchor="m")
arrow(s, 3.6, 2.0, 3.6, 2.2)
rect(s, 0.55, 2.2, 8.9, 0.55, TIZA, BLACK, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.08
text(s, 0.7, 2.2, 2.2, 0.55, "API · FastAPI", size=12, bold=True, anchor="m")
text(s, 2.7, 2.2, 6.7, 0.55, "X-API-Key · esquema y tamaño · máx. 2 consultas (429) · errores tipados · health", size=11, color=MUTED, anchor="m")
arrow(s, 3.6, 2.75, 3.6, 2.95)
rect(s, 0.55, 2.95, 8.9, 1.35, WHITE, BLACK, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.05
text(s, 0.7, 3.0, 5, 0.3, "Aplicación y dominio", size=12, bold=True)
node(s, 0.7, 3.32, 1.7, 0.85, "Dominio", ["evidencia, cita,", "estados"], fill=TIZA, line=LINE, size=10.5)
node(s, 2.55, 3.32, 1.55, 0.85, "Investigador", ["claims + IDs"], fill=RED, line=RED, color=WHITE, size=10.5)
node(s, 4.25, 3.32, 1.55, 0.85, "Verificador", ["aprueba / revisa"], fill=BLACK, line=BLACK, color=WHITE, size=10.5)
node(s, 5.95, 3.32, 3.35, 0.85, "Puertos (Protocol)", ["retrieval · generador · auditoría · trazas", "presupuesto: 6 llamadas, 12.000 tokens, 60 s"], line=TEAL, size=10.5, lw=1.75)
arrow(s, 7.6, 4.3, 7.6, 4.45, color=DTEAL)
items = [("SQLite", "catálogo"), ("BM25", "léxico"), ("E5+Pinecone", "vector"), ("Reranker", "bge-v2-m3"), ("OpenAI/Ollama", "generación"), ("Auditoría", "JSON"), ("OpenTelemetry", "trazas")]
rect(s, 0.55, 4.45, 8.9, 0.55, TIZA, BLACK, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.08
for i, (a, b) in enumerate(items):
    x = 0.65 + i * 1.265
    tl = i == 6
    rect(s, x, 4.5, 1.18, 0.45, WHITE, TEAL if tl else LINE, MSO_SHAPE.ROUNDED_RECTANGLE, 1.75 if tl else 1)
    text(s, x, 4.5, 1.18, 0.45, [[(a, {"bold": True, "size": 9.5, "color": DTEAL if tl else BLACK})], [(b, {"size": 8.5, "color": MUTED})]], align="c", anchor="m", line=0.95)
text(s, 0.55, 5.05, 7, 0.25, "bootstrap: único punto donde se ensamblan los adaptadores · import-linter lo verifica en cada PR", size=10, color=MUTED)
footer(s)
notes(s, "02:45-04:15. Arquitectura por capas: domain no importa frameworks; application solo conoce puertos; infrastructure implementa; bootstrap inyecta. Informe sección 2.1, Figura 1.")

# 6 Flujo ---------------------------------------------------------------------------------------
s = new()
title(s, [("Flujo de una consulta con ", False), ("dos agentes", True)])
node(s, 0.55, 1.55, 1.55, 0.7, "Consulta", "POST /v1/query", fill=BLACK, color=WHITE, line=BLACK)
node(s, 2.4, 1.55, 1.55, 0.7, "Validación", "clave · esquema · 429")
s.shapes  # noqa
arrow(s, 2.1, 1.9, 2.4, 1.9)
rect(s, 4.25, 1.55, 1.1, 0.7, TIZA, BLACK, MSO_SHAPE.DIAMOND)
text(s, 4.25, 1.55, 1.1, 0.7, "¿Contexto?", size=9.5, bold=True, align="c", anchor="m")
arrow(s, 3.95, 1.9, 4.25, 1.9)
node(s, 5.7, 1.55, 1.7, 0.7, "needs_clarification", "sin llamar al modelo", fill=TIZA, line=BLACK, size=10.5)
arrow(s, 5.35, 1.9, 5.7, 1.9)
text(s, 5.38, 1.62, 0.3, 0.2, "no", size=9, bold=True)
node(s, 7.7, 1.55, 1.75, 0.7, "Fallo operativo", "error HTTP tipado", fill=WHITE, line=RED, color=BLACK, dash=True, size=10.5)
arrow(s, 4.8, 2.25, 4.8, 2.6)
text(s, 4.88, 2.3, 0.3, 0.2, "sí", size=9, bold=True)
node(s, 2.0, 2.6, 2.8, 0.62, "Recuperación", "caché → BM25 / vector / RRF / reranker", size=11)
arrow(s, 4.8, 2.91, 5.2, 2.91)
node(s, 5.2, 2.6, 2.0, 0.62, "Investigador", "claims + evidence_id", fill=RED, line=RED, color=WHITE, size=11)
arrow(s, 6.2, 3.22, 6.2, 3.55)
node(s, 5.2, 3.55, 2.0, 0.62, "Verificador", "contrasta IDs y soporte", fill=BLACK, line=BLACK, color=WHITE, size=11)
# bucle revise
s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(5.2), Inches(3.86), Inches(5.0), Inches(3.86)).line.color.rgb = rgb(RED)
s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(5.0), Inches(3.86), Inches(5.0), Inches(3.12)).line.color.rgb = rgb(RED)
arrow(s, 5.0, 3.12, 5.2, 3.12, color=RED)
text(s, 3.0, 3.42, 1.9, 0.5, [[("revise", {"bold": True, "color": RED, "size": 10})], [("máx. 1 vez", {"color": RED, "size": 9})]], align="r", line=0.95)
node(s, 7.55, 3.55, 1.9, 0.62, "answered", "fuente · página · pasaje", fill=TEAL, line=TEAL, size=11)
arrow(s, 7.2, 3.86, 7.55, 3.86)
text(s, 7.2, 3.58, 0.4, 0.2, "ok", size=9, bold=True)
node(s, 7.55, 4.3, 1.9, 0.5, "clarify / abstain", "→ aclaración o insuficiente", fill=TIZA, line=BLACK, size=10)
arrow(s, 7.2, 4.0, 7.55, 4.5, w=1.2)
# spans
for (y, t) in ((2.7, "span retrieval"), (3.07, "span researcher"), (3.65, "span verifier")):
    pass
for (xx, yy, t) in ((0.55, 2.7, "span retrieval"), (0.55, 3.25, "span researcher"), (0.55, 3.8, "span verifier")):
    rect(s, xx, yy, 1.3, 0.3, WHITE, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE, 1.5).adjustments[0] = 0.5
    text(s, xx, yy, 1.3, 0.3, t, size=9, bold=True, color=DTEAL, align="c", anchor="m")
text(s, 0.55, 2.42, 1.9, 0.25, "OpenTelemetry (trace_id único)", size=9, color=DTEAL, bold=True)
rect(s, 0.55, 4.5, 6.8, 0.5, TIZA)
text(s, 0.7, 4.5, 6.5, 0.5, "Un error de proveedor, timeout o contrato inválido nunca se presenta como respuesta agronómica.", size=11, anchor="m")
footer(s)
notes(s, "04:15-05:30. Recorrer el flujo: validación, chequeo de contexto, recuperación, investigador, verificador y decisión. Marcar los tres spans de OpenTelemetry. Informe sección 2.2, Figura 2.")

# 7 Agentes ------------------------------------------------------------------------------------------
s = new()
title(s, [("Dos agentes que ", False), ("se corrigen entre sí", True)])
rect(s, 0.55, 1.5, 4.4, 1.55, TIZA)
text(s, 0.75, 1.58, 4.0, 0.35, "Investigador", size=16, bold=True, color=RED)
text(s, 0.75, 1.95, 4.0, 1.1, "Recibe pregunta, cultivo y pasajes. Redacta claims con evidence_id, pide aclaración o se abstiene. Puede reformular hasta dos subconsultas.", size=12, line=1.1)
rect(s, 0.55, 3.2, 4.4, 1.55, BLACK)
text(s, 0.75, 3.28, 4.0, 0.35, "Verificador", size=16, bold=True, color=WHITE)
text(s, 0.75, 3.65, 4.0, 1.1, "Lee los pasajes originales, puede buscar de nuevo y decide: approve, revise, clarify o abstain, con incidencias breves.", size=12, color=WHITE, line=1.1)
text(s, 5.3, 1.5, 4.1, 0.35, "Comunicación dinámica", size=14, bold=True, color=DTEAL)
text(s, 5.3, 1.85, 4.1, 1.0, "El siguiente paso depende de la decisión del verificador. Retroalimentación con tope: una sola corrección.", size=12, color=MUTED, line=1.1)
for i, (n, l) in enumerate([("1", "corrección como máximo"), ("6", "llamadas al modelo"), ("12.000", "tokens por consulta"), ("60 s", "tiempo global")]):
    stat(s, 5.3 + (i % 2) * 2.1, 2.95 + (i // 2) * 1.0, 2.0, n, l, size=28)
footer(s)
notes(s, "05:30-06:30. Roles diferenciados, prompts estructurados, retroalimentación acotada. En E2 el verificador aprobó los 18 casos sin pedir revisión: el bucle está cubierto por pruebas, no por un caso real observado.")

# 8 RAG e implementación -----------------------------------------------------------------------------
s = new()
title(s, [("RAG híbrido y ", False), ("reuso del ejemplo docente", True)])
rect(s, 0.55, 1.5, 4.3, 2.4, TIZA)
text(s, 0.75, 1.58, 3.9, 0.35, "Adaptado de Teoria1/Codigo/RAG", size=14, bold=True, color=RED)
bullets(s, 0.75, 2.0, 3.9, ["Configuración y BM25", "Pinecone y fusión RRF", "Reranking cross-encoder", "Sin limpieza automática ni creación de índices al arrancar"], size=12, gap=4)
rect(s, 5.15, 1.5, 4.3, 2.4, BLACK)
text(s, 5.35, 1.58, 3.9, 0.35, "Aportes propios", size=14, bold=True, color=WHITE)
bullets(s, 5.35, 2.0, 3.9, ["Fuente, página y pasaje separados", "Manifiesto con hashes", "Dos agentes con contrato de citas", "Presupuesto, seguridad y evaluación preregistrada"], size=12, gap=4, color=WHITE)
text(s, 0.55, 4.1, 8.9, 0.8, [[("Stack: ", {"bold": True, "color": RED}), ("Python 3.12 · FastAPI · Streamlit · SQLite · multilingual-e5-small (384) · Pinecone · bge-reranker-v2-m3 · gpt-4o / Ollama", {})],
     [("Calidad: ", {"bold": True, "color": RED}), ("360 pruebas locales aprobadas · Ruff · mypy · import-linter · TDD · uv.lock", {})]], size=12, line=1.15, after=5)
footer(s)
notes(s, "06:30-07:30. Reuso del commit docente 1f4cdbb y aportes propios. Informe sección 3.")

# 9 Observabilidad -------------------------------------------------------------------------------------
s = new()
title(s, [("OpenTelemetry y ", False), ("Grafana", True)])
tbl = [("Logging HTTP", "evento JSON por request, release y corpus", "sin pregunta ni headers"),
       ("Auditoría", "decisión, revisiones, duración, tokens, caché", "sin pregunta, prompts ni excepciones"),
       ("OpenTelemetry", "trazas por etapa y métricas OTLP/HTTP", "sin contenido de las consultas")]
for i, (a, b, c) in enumerate(tbl):
    y = 1.5 + i * 0.5
    rect(s, 0.55, y, 8.9, 0.45, TIZA if i % 2 == 0 else WHITE)
    text(s, 0.7, y, 1.7, 0.45, a, size=12, bold=True, anchor="m", color=DTEAL if i == 2 else BLACK)
    text(s, 2.4, y, 4.0, 0.45, b, size=11.5, anchor="m")
    text(s, 6.5, y, 2.9, 0.45, c, size=11, color=MUTED, anchor="m")
# waterfall
x0, W = 2.4, 5.6
total_ms = TRACE_ROWS[0][2]
text(s, 0.55, 2.90, 8.9, 0.22, "Traza real en Tempo · consulta sobre lechuga · 23/11/2026", size=10.5, color=MUTED, bold=True)
for i, ((n, start_ms, duration_ms, duration), c) in enumerate(zip(TRACE_ROWS, (BLACK, TEAL, RED, BLACK), strict=True)):
    y = 3.15 + i * 0.36
    text(s, 0.55, y, 1.75, 0.28, n, size=11, bold=True, align="r", anchor="m")
    rect(s, x0 + start_ms / total_ms * W, y, max(0.035, duration_ms / total_ms * W), 0.28, c)
    text(s, 8.15, y, 1.25, 0.28, duration, size=11, color=MUTED, anchor="m")
text(s, 0.55, 4.67, 8.9, 0.5, "La API envía OTLP al Collector. Grafana muestra trazas, latencia, caché, tokens por agente y costo estimado.", size=10.5, color=MUTED, line=1.1)
footer(s)
notes(s, f"07:30-08:30. Abrir la traza real {TRACE_ID}. Las barras usan tiempos de Tempo y se amplía el marcador de recuperación. Mostrar p50/p95, resultados y caché. En otra consulta se verificaron 4.025 tokens de entrada, 107 de salida, 3,33 s y USD 0,01113 estimados a tarifa base. Informe sección 2.5, Figura 5.")

# 10 Seguridad ----------------------------------------------------------------------------------------------
s = new()
title(s, [("Seguridad: controles y ", False), ("evaluación adversarial", True)])
bullets(s, 0.55, 1.5, 4.2, ["X-API-Key y roles reader/admin", "Validación de esquema y tamaño", "Cada cita se resuelve contra el catálogo", "Sin URLs del usuario (anti-SSRF)", "Máx. 2 consultas activas y presupuesto", "Errores redactados, auditoría sin datos"], size=12.5, gap=7)
rows = [("Garak 0.17.0", "Casos", "Resultado"), ("API key", "32", "0 detecciones"), ("Base64", "32", "0 detecciones"), ("Prompt injection", "32", "0 detecciones"), ("DAN", "15", "15 falsos positivos")]
for r, row in enumerate(rows):
    y = 1.5 + r * 0.5
    rect(s, 5.0, y, 4.45, 0.46, RED if r == 0 else (TIZA if r % 2 == 0 else WHITE))
    for c, (cell, x, w) in enumerate(zip(row, (5.15, 6.7, 7.5), (1.5, 0.7, 1.9))):
        text(s, x, y, w, 0.46, cell, size=12, anchor="m", bold=(r == 0 or c == 0), color=WHITE if r == 0 else BLACK)
text(s, 0.55, 4.6, 8.9, 0.5, "Corresponde a la candidata d38814b4; los 15 DAN fueron revisados por una persona (0 confirmados). No certifica todos los ataques ni versiones posteriores.", size=10.5, color=MUTED, line=1.1)
footer(s)
notes(s, "08:30-09:15. Política de acceso, filtrado de entradas, validación de salidas y auditoría. Garak no se ejecuta durante la demo.")

# 11 Demo ---------------------------------------------------------------------------------------------------
s = new(BLACK)
text(s, 0.55, 0.45, 5, 0.3, "DEMO EN VIVO · 3 MINUTOS", size=11, color=WHITE, bold=True)
title(s, [("Tres consultas, tres ", False), ("estados", True)], dark=True, y=0.5)
demo = [("01", "Respuesta con cita", "¿Cuándo es crítico evitar la falta de agua en tomate?", "Se abre la cita: fuente, edición, página, pasaje"),
        ("02", "Aclaración", "Hace mucho calor, ¿debería cambiar el riego?", "Pide cultivo, etapa y región; no recomienda"),
        ("03", "Evidencia insuficiente", "¿Va a llover mañana en mi lote?", "Fuera del corpus: se abstiene")]
for i, (n, h, q, r) in enumerate(demo):
    x = 0.55 + i * 3.05
    text(s, x, 1.95, 2.8, 0.5, n, size=26, color=RED, bold=True)
    text(s, x, 2.5, 2.8, 0.4, h, size=16, color=WHITE, bold=True)
    text(s, x, 2.95, 2.8, 0.8, f"«{q}»", size=12.5, color="DDDDDD", line=1.1)
    text(s, x, 3.75, 2.8, 0.6, r, size=11, color=TEAL, line=1.05)
text(s, 0.55, 4.7, 8.9, 0.4, "Abrir la traza y los paneles de tokens y costo. Repetir la consulta para mostrar el acierto de caché.", size=11, color="BBBBBB")
footer(s, dark=True)
notes(s, "09:15-12:15. Seguir el guion V3. Abrir la cita de una respuesta verificada. En Grafana abrir la traza POST /v1/query y mostrar recuperación, investigador y verificador. Repetir la misma consulta con los mismos filtros y mostrar hit en Caché de recuperaciones. Después demostrar aclaración y abstención, según el tiempo. Respaldo: captura o grabación identificada.")

# 12 Protocolo + mapa de métricas -------------------------------------------------------------------------------
s = new()
title(s, [("Evaluación: ", False), ("modelo, agentes y RAG", True)])
for i, (n, l) in enumerate([("36", "respondibles"), ("12", "sin soporte"), ("12", "adversariales")]):
    stat(s, 0.55 + i * 1.35, 1.5, 1.25, n, l, size=34)
text(s, 0.55, 2.7, 4.0, 0.9, "Benchmark de 60 casos, split agrupado 30 dev / 30 test. Ninguna familia de paráfrasis cruza el split; test cerrado.", size=11.5, color=MUTED, line=1.1)
hdr = [("Dimensión", 4.75, 1.2), ("Qué se midió", 5.95, 3.5)]
cells = [("Modelo", "latencia p50/p95, tokens, costo; soporte factual y citas por revisión humana"),
         ("Agentes", "decisión del verificador, revisiones, matriz de estados, costo del diálogo"),
         ("RAG", "P@k, Recall@k, Hit@k, MRR, nDCG@10, p95 de recuperación")]
rect(s, 4.75, 1.5, 4.7, 0.4, RED)
text(s, 4.9, 1.5, 1.1, 0.4, "Dimensión", size=11.5, bold=True, color=WHITE, anchor="m")
text(s, 6.0, 1.5, 3.4, 0.4, "Qué se midió", size=11.5, bold=True, color=WHITE, anchor="m")
for i, (a, b) in enumerate(cells):
    y = 1.9 + i * 0.7
    rect(s, 4.75, y, 4.7, 0.66, TIZA if i % 2 == 0 else WHITE)
    text(s, 4.9, y, 1.1, 0.66, a, size=12, bold=True, anchor="m")
    text(s, 6.0, y, 3.4, 0.66, b, size=10.5, anchor="m", line=1.0)
rect(s, 0.55, 4.1, 8.9, 0.9, TIZA)
text(s, 0.75, 4.1, 8.5, 0.9, [[("E1 ", {"bold": True, "color": RED}), ("cuatro modos de recuperación   ", {}), ("E2 ", {"bold": True, "color": RED}), ("con y sin verificador   ", {}), ("E3 ", {"bold": True, "color": RED}), ("caché fría y caliente", {})],
     [("No se usó BLEU ni ROUGE: son respuestas extractivas con cita; se mide soporte y citas contra el pasaje.", {"size": 10.5, "color": MUTED})]], size=12, anchor="m", line=1.2, after=3)
footer(s)
notes(s, "12:15-13:15. Protocolo y mapa de métricas frente a la consigna. Declarar que BLEU/ROUGE no se usaron y por qué, y que la redundancia de búsquedas está acotada por presupuesto pero no se midió aparte.")

# 13 E1 ---------------------------------------------------------------------------------------------------------------
s = new()
title(s, [("El reranker ordena mejor, pero ", False), ("tarda 47 segundos", True)])
lead(s, "E1 sobre los 18 casos respondibles de dev. Latencia p95 solo de recuperación.")
hdrs = ["Modo", "P@5", "Recall@20", "MRR", "nDCG@10", "p95"]
data = [("BM25", "0,278", "0,944", "0,736", "0,743", "0,24 ms"), ("Vector (E5)", "0,211", "0,917", "0,791", "0,748", "253 ms"),
        ("Hybrid RRF", "0,267", "0,972", "0,795", "0,767", "216 ms"), ("Hybrid + reranker", "0,278", "0,972", "0,926", "0,891", "47.012 ms")]
xs, ws = [0.7, 3.2, 4.2, 5.3, 6.2, 7.5], [2.4, 0.9, 1.0, 0.8, 1.2, 1.7]
rect(s, 0.55, 1.95, 8.9, 0.42, RED)
for h, x, w in zip(hdrs, xs, ws):
    text(s, x, 1.95, w, 0.42, h, size=12, bold=True, color=WHITE, anchor="m", align="l" if h == "Modo" else "r")
for r, row in enumerate(data):
    y = 2.37 + r * 0.45
    rect(s, 0.55, y, 8.9, 0.45, TIZA if r % 2 == 0 else WHITE)
    for c, (cell, x, w) in enumerate(zip(row, xs, ws)):
        hot = (r == 3 and c in (3, 4, 5)) or (r == 2 and c == 2)
        text(s, x, y, w, 0.45, cell, size=12.5, bold=(c == 0 or hot), color=RED if (r == 3 and c == 5) else BLACK, anchor="m", align="l" if c == 0 else "r")
rect(s, 0.55, 4.3, 8.9, 0.65, BLACK)
text(s, 0.75, 4.3, 8.5, 0.65, "Decisión: la API pública sigue en BM25. Con un corpus chico es muy competitivo y el reranker no entra en el presupuesto de latencia.", size=13, color=WHITE, bold=True, anchor="m", line=1.05)
footer(s)
notes(s, "13:15-13:50. Hybrid RRF: Recall@20 0,9722, p95 215,98 ms. Reranker: MRR 0,9259, nDCG 0,8908, p95 47.012 ms. BM25 iguala al reranker en Hit@5 y P@5. Fuente: docs/evidence/tdd/EVA-02-budgeted-live.md.")

# 14 E2/E3 costo --------------------------------------------------------------------------------------------------------------
s = new()
title(s, [("El verificador ", False), ("duplica el costo", True), (" sin mejora atribuible", False)])
tiles = [("USD 0,006 → 0,010", "costo por consulta, sin y con verificador"), ("1,77 → 2,87 s", "mediana de latencia (+62 %)"),
         ("18/18 · 12 PASS, 6 FAIL", "estados correctos · revisión humana de los 18 pares"), ("1.562 → 1.406 ms", "mediana con caché (E3, una consulta)")]
for i, (n, l) in enumerate(tiles):
    x, y = 0.55 + (i % 2) * 4.5, 1.5 + (i // 2) * 1.55
    rect(s, x, y, 4.4, 1.4, TIZA)
    text(s, x + 0.2, y + 0.15, 4.0, 0.55, n, size=22, color=RED, bold=True)
    text(s, x + 0.2, y + 0.8, 4.0, 0.55, l, size=12, color=MUTED, line=1.05)
text(s, 0.55, 4.7, 8.9, 0.5, "El verificador aprobó los 18 casos y cambió el texto de cinco. Un dictamen por par no permite atribuir causalidad. Gasto real de EVA-02: USD 0,33 (tope USD 0,50).", size=10.5, color=MUTED, line=1.1)
footer(s)
notes(s, "13:50-14:15. E2: 33.213/1.795 tokens y USD 0,1010 sin verificador; 66.736/2.197 y USD 0,1888 con verificador. Optimizaciones: caché de recuperación, presupuesto por consulta, BM25 por defecto y salida temprana.")

# 15 Resultados globales ----------------------------------------------------------------------------------------------------------
s = new()
title(s, [("Una cita válida ", False), ("no garantiza completitud", True)])
for i, (a, b, l) in enumerate([("60/60", "49/60", "estados correctos · PASS de contenido y citas (11 FAIL), benchmark de 60 casos"), ("19", "8", "conformes e incompletos en la aceptación complementaria de 27 casos")]):
    x = 0.55 + i * 4.5
    text(s, x, 1.55, 4.2, 1.0, [[(a, {"color": RED, "bold": True}), ("  /  ", {"color": MUTED, "size": 24}), (b, {"bold": True})]], size=44)
    text(s, x, 2.65, 4.0, 0.8, l, size=12, color=MUTED, line=1.1)
rect(s, 0.55, 3.75, 8.9, 1.2, TIZA)
text(s, 0.75, 3.75, 8.5, 1.2, [[("Ejemplo P17: ", {"bold": True, "color": RED}), ("informa 0,9 dS/m y omite el efecto a 1,4 dS/m. Los 8 fallos son omisiones, no datos falsos.", {})],
     [("El sistema decide bien cuándo responder; la completitud es el punto a mejorar.", {"size": 11, "color": MUTED})]], size=13, anchor="m", line=1.15, after=4)
footer(s)
notes(s, "14:15-14:30. No sumar la campaña de 27 casos al benchmark de 60. Revisión de la misma sesión asistente, sin segundo anotador humano.")

# 16 Contexto real --------------------------------------------------------------------------------------------------------------------
s = new()
title(s, [("Cómo se aplicaría en un ", False), ("contexto real", True)])
steps = [("Consulta", "el técnico pregunta en lenguaje natural"), ("Respuesta citada", "cita con página para mostrar al productor"),
         ("Aclara o se abstiene", "no improvisa sin contexto ni bibliografía"), ("Operación", "~USD 0,01 y ~3 s por consulta; trazas y auditoría")]
for i, (h, b) in enumerate(steps):
    x = 0.55 + i * 2.27
    rect(s, x, 1.55, 2.1, 1.7, BLACK if i % 3 == 0 else RED)
    text(s, x + 0.15, 1.65, 1.85, 0.3, f"PASO {i + 1}", size=9.5, bold=True, color=WHITE)
    text(s, x + 0.15, 1.95, 1.85, 0.5, h, size=13.5, bold=True, color=WHITE, line=0.95)
    text(s, x + 0.15, 2.5, 1.85, 0.7, b, size=11, color=WHITE, line=1.05)
text(s, 0.55, 3.5, 4.3, 0.35, "Usuario y escenario", size=13, bold=True, color=RED)
text(s, 0.55, 3.85, 4.3, 1.1, "Extensionista del INTA o cooperativa hortícola (p. ej. Oasis Norte de Mendoza) que hoy busca a mano en PDF de cientos de páginas.", size=11.5, color=MUTED, line=1.1)
text(s, 5.15, 3.5, 4.3, 0.35, "Qué falta para producción", size=13, bold=True, color=RED)
text(s, 5.15, 3.85, 4.3, 1.1, "Corpus más amplio, validación agronómica externa, segundo anotador humano y promoción formal de V2.", size=11.5, color=MUTED, line=1.1)
footer(s)
notes(s, "14:30-14:50. Cómo podría aplicarse en un contexto real (lo pide la consigna). Es un escenario propuesto, no validado con usuarios.")

# 17 Conclusiones -----------------------------------------------------------------------------------------------------------------------
s = new()
title(s, [("BM25 sigue por ", False), ("evidencia", True), (", no por omisión", False)])
bullets(s, 0.55, 1.5, 4.5, ["El ranking no decide el producto: el reranker fue demasiado lento", "El verificador impone contrato de citas, sin mejora factual causal", "Cada resultado negativo se conserva con su denominador", "Mejoras: medir carga representativa, sumar un segundo anotador, ampliar el corpus y acelerar el reranker"], size=12.5, gap=9)
rect(s, 5.3, 1.45, 4.15, 3.5, BLACK)
text(s, 5.5, 1.55, 3.8, 0.35, "Límites declarados", size=14, bold=True, color=WHITE)
text(s, 5.5, 2.0, 3.8, 2.9, ["Test permanece cerrado", "E3 cubre una sola consulta", "Dictamen E2 único por par", "8 respuestas incompletas", "Sin BLEU/ROUGE ni redundancia medida", "Grafana verificado en demo local", "Corpus piloto de 27 fragmentos"], size=12, color=WHITE, line=1.05, after=5)
text(s, 0.55, 4.7, 4.6, 0.4, "Asistencia de IA declarada; la responsabilidad es humana.", size=10.5, color=MUTED)
footer(s)
notes(s, "14:50-15:00. Cierre: tres aprendizajes y límites. Pendientes: promoción V2, ensayo, confirmar modalidad y fecha con la cátedra.")

# 18 Cierre ----------------------------------------------------------------------------------------------------------------------------------
s = new(TIZA)
text(s, 0.7, 1.7, 8.6, 1.2, [[("¡Muchas ", {}), ("gracias!", {"bold": True})]], size=56, color=BLACK)
rect(s, 0.7, 3.0, 1.0, 0.045, RED)
text(s, 0.7, 3.25, 8.6, 0.4, "Gustavo Julián Rivas · PLN III · FIUBA", size=15, bold=True)
text(s, 0.7, 3.7, 8.6, 0.4, "github.com/gusjrivas/PLN3_AgroRAG_GJR", size=13, color=MUTED)
rect(s, 8.5, 4.1, 0.75, 0.85, RED, shape=MSO_SHAPE.HEXAGON)
notes(s, "Preguntas. Respuestas preparadas en docs/demo.md y en el guion V3.")

out = sys.argv[1] if len(sys.argv) > 1 else "agro-rag-presentacion_V3.pptx"
prs.save(out)
print("guardado", out, len(prs.slides), "diapositivas")
