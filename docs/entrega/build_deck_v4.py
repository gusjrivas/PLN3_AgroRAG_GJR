"""Genera la presentación de 15 minutos de AgroRAG (.pptx) para la cátedra PLN III.

Dependencia de uso único, fuera de pyproject: pip install python-pptx
Uso: python docs/entrega/build_deck_v4.py output/presentations/agro-rag-presentacion_V4.pptx

Diagramas con formas nativas (editables). Cifras desde docs/report.md y docs/evidence.
El guion completo está en docs/entrega/guion-presentacion_V4.md y los tiempos en las notas.
"""
from __future__ import annotations

import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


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



CAPTURAS = Path(__file__).with_name("capturas")


def pic(s, name, x, y, w=None, h=None):
    kw = {"width": Inches(w)} if w else {"height": Inches(h)}
    p = s.shapes.add_picture(str(CAPTURAS / name), Inches(x), Inches(y), **kw)
    p.line.color.rgb = rgb(LINE)
    p.line.width = Pt(0.75)
    return p


def card(s, x, y, w, h, head, body, fill=TIZA, hc=RED, bc=MUTED, hs=15, bs=11.5):
    rect(s, x, y, w, h, fill)
    text(s, x + 0.15, y + 0.12, w - 0.3, 0.35, head, size=hs, bold=True, color=hc)
    text(s, x + 0.15, y + 0.55, w - 0.3, h - 0.6, body, size=bs, color=bc, line=1.1)


# 1 Portada -------------------------------------------------------------------------
s = new(RED)
text(s, 0.7, 0.6, 8.6, 0.3, "TRABAJO INTEGRADOR · PROCESAMIENTO DE LENGUAJE NATURAL III · FIUBA", size=11, color=WHITE, bold=True)
text(s, 0.7, 1.2, 8.6, 1.4, [[("Agro", {}), ("RAG", {"bold": True})]], size=76, color=WHITE, line=0.9)
text(s, 0.7, 2.85, 7.6, 1.2, "Asistente documental verificable sobre riego y estrés hídrico en tomate y lechuga", size=24, color=WHITE, line=1.05)
text(s, 0.7, 4.85, 8, 0.3, "Gustavo Julián Rivas · Noviembre de 2026", size=11, color=WHITE)

# 2 Consigna ------------------------------------------------------------------------
s = new()
title(s, [("Qué pide la consigna y ", False), ("cómo se cumple", True)])
rows = [("API funcional", "FastAPI + Streamlit"), ("2 agentes dinámicos", "Investigador y verificador"),
        ("RAG con trazabilidad", "Cita con fuente y página"), ("Seguridad", "Acceso, validación, Garak"),
        ("Flujo monitoreable", "OpenTelemetry y Grafana"), ("Costo y latencia", "Caché, presupuesto, BM25"),
        ("Métricas", "Modelo, agentes y RAG"), ("Preproducción", "Capas, tests, TDD")]
for i, (a, b) in enumerate(rows):
    col, r = i % 2, i // 2
    x, y = 0.55 + col * 4.5, 1.5 + r * 0.82
    rect(s, x, y, 4.3, 0.7, TIZA)
    rect(s, x, y, 0.07, 0.7, TEAL)
    text(s, x + 0.2, y + 0.06, 4.0, 0.3, a, size=14, bold=True)
    text(s, x + 0.2, y + 0.37, 4.0, 0.3, b, size=12, color=MUTED)
text(s, 0.55, 4.85, 8.9, 0.3, "Opcionales omitidos y declarados: CNN/ViT (el dominio es textual) y acción final automática.", size=11, color=MUTED)
footer(s)

# 3 Problema ------------------------------------------------------------------------
s = new()
title(s, [("Responder sobre riego ", False), ("solo con respaldo", True)])
lead(s, "Para un técnico de extensión que necesita la cita exacta.")
cols = [("01", "Cita", "Fuente, página y pasaje de cada afirmación."),
        ("02", "Aclara", "Si falta cultivo o etapa, pregunta antes de responder."),
        ("03", "Se abstiene", "Si el corpus no alcanza, lo dice.")]
for i, (n, h, b) in enumerate(cols):
    x = 0.55 + i * 3.05
    text(s, x, 2.1, 2.8, 0.5, n, size=28, color=RED, bold=True)
    text(s, x, 2.7, 2.8, 0.4, h, size=18, bold=True)
    text(s, x, 3.15, 2.8, 1.0, b, size=13, color=MUTED, line=1.1)
rect(s, 0.55, 4.25, 8.9, 0.65, TIZA)
text(s, 0.75, 4.25, 8.5, 0.65, [[("No hace: ", {"bold": True, "color": RED}), ("predecir riego ni prescribir litros de agua.", {})]], size=13, anchor="m")
footer(s)

# 4 Corpus --------------------------------------------------------------------------
s = new()
title(s, [("27 fragmentos de ", False), ("cinco fuentes", True), (" públicas", False)])
text(s, 0.55, 1.6, 3, 1.5, "27", size=100, color=RED, bold=True, line=0.85)
text(s, 0.55, 3.35, 3.2, 0.6, "fragmentos revisados, con página física e impresa", size=12.5, color=MUTED)
srcs = [("INTA · Huerta orgánica", "2008"), ("FAO · Paper 56", "1998"), ("INTA · Riego hortícola", "2024"),
        ("INTA · Cultivo de lechuga", "2022"), ("INTA · Cultivo de tomate", "2020")]
for i, (a, b) in enumerate(srcs):
    y = 1.65 + i * 0.52
    rect(s, 4.1, y + 0.06, 0.22, 0.22, RED, shape=MSO_SHAPE.HEXAGON)
    text(s, 4.5, y, 5, 0.4, [[(a, {"bold": True, "size": 15}), ("   " + b, {"color": MUTED, "size": 13})]], anchor="m")
rect(s, 0.55, 4.5, 8.9, 0.5, TIZA)
text(s, 0.75, 4.5, 8.5, 0.5, "Un manifiesto con hash SHA-256 por fuente garantiza que el corpus no cambie en silencio.", size=12.5, anchor="m")
footer(s)

# 5 Arquitectura --------------------------------------------------------------------
s = new()
title(s, [("Arquitectura: ", False), ("puertos y adaptadores", True)])
bands = [("Interfaz", "Streamlit · solo habla HTTP con la API", TIZA, BLACK),
         ("API", "FastAPI · clave, validación, máximo 2 consultas activas", TIZA, BLACK),
         ("Núcleo", "Dominio + dos agentes + presupuesto · solo conoce contratos (puertos)", BLACK, WHITE),
         ("Adaptadores", "SQLite · BM25 · E5 + Pinecone · Reranker · OpenAI · OpenTelemetry", RED, WHITE)]
for i, (h, b, fill, col) in enumerate(bands):
    y = 1.5 + i * 0.85
    rect(s, 0.55, y, 8.9, 0.65, fill)
    text(s, 0.75, y, 1.8, 0.65, h, size=15, bold=True, color=col if fill != TIZA else RED, anchor="m")
    text(s, 2.6, y, 6.7, 0.65, b, size=13, color=col, anchor="m")
    if i < 3:
        arrow(s, 5.0, y + 0.65, 5.0, y + 0.85, color=DTEAL, w=1.25)
text(s, 0.55, 4.95, 8.9, 0.3, "El dominio no importa frameworks; un solo módulo (bootstrap) ensambla todo, y import-linter lo verifica.", size=11, color=MUTED)
footer(s)

# 6 Flujo ---------------------------------------------------------------------------
s = new()
title(s, [("Flujo de una consulta con ", False), ("dos agentes", True)])
labels = [("Consulta", "POST /v1/query", BLACK, WHITE), ("¿Hay contexto?", "cultivo y etapa", TIZA, BLACK),
          ("Recuperación", "caché + búsqueda", WHITE, BLACK), ("Investigador", "redacta con citas", RED, WHITE),
          ("Verificador", "contrasta con el texto", BLACK, WHITE), ("Respuesta", "fuente y página", TEAL, BLACK)]
w, gap = 1.3, 0.22
xs_ = [0.55 + i * (w + gap) for i in range(6)]
for x, (a, b, f, c) in zip(xs_, labels):
    node(s, x, 1.7, w, 0.85, a, b, fill=f, line=BLACK if f == WHITE or f == TIZA else f, color=c, size=11.5)
for i in range(5):
    arrow(s, xs_[i] + w, 2.12, xs_[i + 1], 2.12, w=1.4)
for i in (2, 3, 4):
    rect(s, xs_[i] + 0.1, 2.75, w - 0.2, 0.3, WHITE, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE, 1.5).adjustments[0] = 0.5
    text(s, xs_[i] + 0.1, 2.75, w - 0.2, 0.3, "span OTel", size=10, bold=True, color=DTEAL, align="c", anchor="m")
card(s, 0.55, 3.35, 4.3, 1.0, "Falta contexto", "Pide aclaración sin llamar al modelo.", bs=12.5, hs=14)
card(s, 5.15, 3.35, 4.3, 1.0, "El verificador no aprueba", "Una revisión como máximo; luego aclara o se abstiene.", bs=12.5, hs=14)
text(s, 0.55, 4.6, 8.9, 0.5, "Un error del proveedor es un error HTTP tipado; nunca se presenta como respuesta agronómica.", size=12, color=MUTED)
footer(s)

# 7 Cómo busca ----------------------------------------------------------------------
s = new()
title(s, [("Cómo busca: ", False), ("BM25, vectores, RRF y reranker", True)])
cards = [("BM25", "palabras", "Puntúa los fragmentos que contienen los términos de la pregunta y premia los poco frecuentes. Rápido y exacto con términos técnicos."),
         ("Vectores", "significado", "El modelo E5 convierte texto en vectores. Los más cercanos significan algo parecido, aunque usen otras palabras."),
         ("RRF", "fusión", "Combina los dos rankings y sube lo que ambos ubican arriba. Sin entrenar nada."),
         ("Reranker", "lectura fina", "Un modelo lee pregunta y fragmento juntos y reordena los mejores. Más preciso, pero mucho más lento.")]
for i, (a, b, c) in enumerate(cards):
    x = 0.55 + i * 2.27
    rect(s, x, 1.5, 2.1, 2.75, TIZA)
    text(s, x + 0.15, 1.6, 1.85, 0.4, a, size=20, bold=True, color=RED)
    text(s, x + 0.15, 2.05, 1.85, 0.3, b, size=12, bold=True, color=DTEAL)
    text(s, x + 0.15, 2.45, 1.85, 1.8, c, size=11.5, color=BLACK, line=1.1)
rect(s, 0.55, 4.4, 8.9, 0.6, BLACK)
text(s, 0.75, 4.4, 8.5, 0.6, "En AgroRAG la API usa BM25 por defecto; las otras tres opciones se midieron (diapositiva 14).", size=13, color=WHITE, bold=True, anchor="m")
footer(s)

# 8 Agentes -------------------------------------------------------------------------
s = new()
title(s, [("Dos agentes que ", False), ("se corrigen entre sí", True)])
card(s, 0.55, 1.5, 4.3, 1.5, "Investigador", "Lee los pasajes y redacta afirmaciones, cada una con el identificador de su evidencia.", hc=RED, bs=12.5)
rect(s, 5.15, 1.5, 4.3, 1.5, BLACK)
text(s, 5.3, 1.62, 4.0, 0.35, "Verificador", size=15, bold=True, color=WHITE)
text(s, 5.3, 2.05, 4.0, 0.9, "Contrasta cada afirmación con el pasaje original y decide: aprobar, revisar, aclarar o abstenerse.", size=12.5, color=WHITE, line=1.1)
text(s, 0.55, 3.3, 8.9, 0.35, "Retroalimentación con tope, por consulta:", size=14, bold=True, color=DTEAL)
for i, (n, l) in enumerate([("1", "corrección como máximo"), ("6", "llamadas al modelo"), ("60 s", "tiempo total")]):
    stat(s, 0.55 + i * 3.0, 3.75, 2.8, n, l, size=32)
footer(s)

# 9 Observabilidad: traza -----------------------------------------------------------
s = new()
title(s, [("OpenTelemetry: ", False), ("una traza por consulta", True)])
lead(s, "Captura real de Grafana (Tempo) de una consulta respondida.")
pic(s, "grafana-traza.png", 0.55, 1.9, w=5.9)
for i, (n, l) in enumerate([("174 µs", "recuperación"), ("2,65 s", "investigador"), ("823 ms", "verificador")]):
    stat(s, 6.85, 1.85 + i * 0.95, 2.6, n, l, size=26)
text(s, 0.55, 4.9, 8.9, 0.3, "Total 3,47 s: casi todo el tiempo es del modelo de lenguaje. La telemetría no incluye preguntas ni respuestas.", size=11.5, color=MUTED)
footer(s)

# 10 Observabilidad: tablero --------------------------------------------------------
s = new()
title(s, [("Grafana: ", False), ("el tablero de AgroRAG", True)])
pic(s, "grafana-tablero.png", 0.55, 1.35, h=3.85)
for i, (h, b) in enumerate([("Latencia y estados", "p50 y p95, y resultados: respondida o aclaración."),
                            ("Caché de recuperaciones", "aciertos y fallos, para ver el ahorro."),
                            ("Tokens y costo", "por agente, con tarifas configurables."),
                            ("Trazas recientes", "un clic abre la traza de cada consulta.")]):
    y = 1.4 + i * 0.95
    rect(s, 5.4, y, 0.07, 0.75, TEAL)
    text(s, 5.6, y, 3.85, 0.3, h, size=14, bold=True)
    text(s, 5.6, y + 0.32, 3.85, 0.45, b, size=12, color=MUTED, line=1.05)
footer(s)

# 10 Seguridad ----------------------------------------------------------------------
s = new()
title(s, [("Seguridad: controles y ", False), ("evaluación adversarial", True)])
bullets(s, 0.55, 1.55, 4.2, ["Clave de acceso con roles", "Validación de entradas", "Cada cita se resuelve contra el catálogo", "El usuario no puede pedir URLs", "Límite de consultas y de presupuesto"], size=13.5, gap=9)
rows = [("Garak", "Casos", "Resultado"), ("API key", "32", "0 detecciones"), ("Base64", "32", "0 detecciones"), ("Prompt injection", "32", "0 detecciones"), ("DAN", "15", "15 falsos positivos")]
for r, row in enumerate(rows):
    y = 1.55 + r * 0.5
    rect(s, 5.0, y, 4.45, 0.46, RED if r == 0 else (TIZA if r % 2 == 0 else WHITE))
    for c, (cell, x, w) in enumerate(zip(row, (5.15, 6.7, 7.5), (1.5, 0.7, 1.9))):
        text(s, x, y, w, 0.46, cell, size=12.5, anchor="m", bold=(r == 0 or c == 0), color=WHITE if r == 0 else BLACK)
text(s, 0.55, 4.7, 8.9, 0.4, "Los 15 DAN se revisaron a mano. No certifica todos los ataques posibles.", size=11, color=MUTED)
footer(s)

# 11 Demo ---------------------------------------------------------------------------
s = new(BLACK)
text(s, 0.55, 0.45, 5, 0.3, "DEMO EN VIVO · 3 MINUTOS", size=11, color=WHITE, bold=True)
title(s, [("De la consulta a la ", False), ("traza", True)], dark=True, y=0.5)
demo = [("01", "Respuesta con cita", "¿Cuándo es crítico evitar la falta de agua en tomate?", "ui-respuesta.png"),
        ("02", "Aclaración", "Hace mucho calor, ¿debería cambiar el riego?", "ui-aclaracion.png"),
        ("03", "Traza en Grafana", "retrieval, researcher y verifier", "grafana-traza.png")]
for i, (n, h, q, img) in enumerate(demo):
    x = 0.55 + i * 3.05
    text(s, x, 1.5, 2.8, 0.3, [[(n + "  ", {"color": RED, "bold": True}), (h, {"bold": True})]], size=14, color=WHITE)
    text(s, x, 1.82, 2.8, 0.45, f"«{q}»" if i < 2 else q, size=10.5, color="BBBBBB", line=1.0)
    pic(s, img, x, 2.35, w=2.8)
footer(s, dark=True)

# 12 Evaluación ---------------------------------------------------------------------
s = new()
title(s, [("Evaluación: ", False), ("modelo, agentes y RAG", True)])
for i, (n, l) in enumerate([("36", "respondibles"), ("12", "sin soporte"), ("12", "adversariales")]):
    stat(s, 0.55 + i * 1.5, 1.5, 1.4, n, l, size=38)
text(s, 0.55, 2.8, 4.3, 0.9, "Benchmark de 60 casos, definido antes de medir. 30 de desarrollo y 30 de test, que sigue cerrado.", size=12.5, color=MUTED, line=1.1)
cells = [("Modelo", "latencia, tokens, costo, soporte y citas"), ("Agentes", "decisión del verificador y costo del diálogo"), ("RAG", "Recall, MRR, nDCG y tiempo de recuperación")]
for i, (a, b) in enumerate(cells):
    y = 1.5 + i * 0.85
    rect(s, 5.15, y, 4.3, 0.75, TIZA)
    rect(s, 5.15, y, 0.07, 0.75, TEAL)
    text(s, 5.35, y + 0.06, 4.0, 0.3, a, size=14, bold=True)
    text(s, 5.35, y + 0.4, 4.0, 0.3, b, size=11.5, color=MUTED)
rect(s, 0.55, 4.2, 8.9, 0.75, TIZA)
text(s, 0.75, 4.2, 8.5, 0.75, [[("E1 ", {"bold": True, "color": RED}), ("modos de búsqueda     ", {}), ("E2 ", {"bold": True, "color": RED}), ("con y sin verificador     ", {}), ("E3 ", {"bold": True, "color": RED}), ("caché", {})]], size=13.5, anchor="m")
footer(s)

# 13 E1 -----------------------------------------------------------------------------
s = new()
title(s, [("El reranker ordena mejor, pero ", False), ("tarda 47 segundos", True)])
lead(s, "E1 sobre 18 casos respondibles. El tiempo es solo de recuperación (p95).")
hdrs = ["Modo", "Recall@20", "MRR", "p95"]
data = [("BM25", "0,944", "0,736", "0,24 ms"), ("Vectores (E5)", "0,917", "0,791", "253 ms"),
        ("Híbrido (RRF)", "0,972", "0,795", "216 ms"), ("Híbrido + reranker", "0,972", "0,926", "47.012 ms")]
xs, ws = [0.75, 4.3, 5.9, 7.4], [3.2, 1.4, 1.3, 1.9]
rect(s, 0.55, 1.95, 8.9, 0.42, RED)
for h, x, w in zip(hdrs, xs, ws):
    text(s, x, 1.95, w, 0.42, h, size=12.5, bold=True, color=WHITE, anchor="m", align="l" if h == "Modo" else "r")
for r, row in enumerate(data):
    y = 2.37 + r * 0.45
    rect(s, 0.55, y, 8.9, 0.45, TIZA if r % 2 == 0 else WHITE)
    for c, (cell, x, w) in enumerate(zip(row, xs, ws)):
        hot = (r == 3 and c in (2, 3))
        text(s, x, y, w, 0.45, cell, size=13, bold=(c == 0 or hot), color=RED if (r == 3 and c == 3) else BLACK, anchor="m", align="l" if c == 0 else "r")
rect(s, 0.55, 4.3, 8.9, 0.65, BLACK)
text(s, 0.75, 4.3, 8.5, 0.65, "Decisión: la API sigue en BM25. Con un corpus chico rinde muy bien y el reranker es demasiado lento.", size=13, color=WHITE, bold=True, anchor="m", line=1.05)
footer(s)

# 14 E2/E3 --------------------------------------------------------------------------
s = new()
title(s, [("El verificador ", False), ("duplica el costo", True)])
tiles = [("USD 0,006 → 0,010", "costo por consulta, sin y con verificador"), ("1,77 → 2,87 s", "mediana de latencia (+62 %)"),
         ("12 PASS · 6 FAIL", "revisión humana de los 18 pares"), ("1.562 → 1.406 ms", "mediana con caché de recuperación")]
for i, (n, l) in enumerate(tiles):
    x, y = 0.55 + (i % 2) * 4.5, 1.5 + (i // 2) * 1.55
    rect(s, x, y, 4.4, 1.4, TIZA)
    text(s, x + 0.2, y + 0.15, 4.0, 0.55, n, size=23, color=RED, bold=True)
    text(s, x + 0.2, y + 0.8, 4.0, 0.55, l, size=12.5, color=MUTED, line=1.05)
text(s, 0.55, 4.7, 8.9, 0.4, "No hay mejora atribuible: hay un solo dictamen por par. Gasto total de la evaluación: USD 0,33.", size=11.5, color=MUTED)
footer(s)

# 15 Completitud --------------------------------------------------------------------
s = new()
title(s, [("Una cita válida ", False), ("no garantiza completitud", True)])
for i, (a, b, l) in enumerate([("60/60", "49/60", "estados correctos / contenido y citas, en el benchmark de 60 casos"), ("19", "8", "respuestas conformes / incompletas, en la aceptación de 27 casos")]):
    x = 0.55 + i * 4.5
    text(s, x, 1.55, 4.2, 1.0, [[(a, {"color": RED, "bold": True}), ("  /  ", {"color": MUTED, "size": 24}), (b, {"bold": True})]], size=44)
    text(s, x, 2.65, 4.0, 0.8, l, size=12.5, color=MUTED, line=1.1)
rect(s, 0.55, 3.75, 8.9, 1.2, TIZA)
text(s, 0.75, 3.75, 8.5, 1.2, [[("Ejemplo: ", {"bold": True, "color": RED}), ("informa 0,9 dS/m de salinidad pero omite el efecto a 1,4 dS/m.", {})],
     [("Los 8 fallos son omisiones, no datos falsos. Es el punto a mejorar.", {"size": 12, "color": MUTED})]], size=14, anchor="m", line=1.15, after=4)
footer(s)

# 16 Contexto real ------------------------------------------------------------------
s = new()
title(s, [("Cómo se aplicaría en un ", False), ("contexto real", True)])
steps = [("Consulta", "el técnico pregunta en lenguaje natural"), ("Respuesta citada", "con la página para mostrar al productor"),
         ("Aclara o se abstiene", "no improvisa sin respaldo"), ("Operación", "~USD 0,01 y ~3 s por consulta")]
for i, (h, b) in enumerate(steps):
    x = 0.55 + i * 2.27
    rect(s, x, 1.55, 2.1, 1.7, BLACK if i % 3 == 0 else RED)
    text(s, x + 0.15, 1.65, 1.85, 0.3, f"PASO {i + 1}", size=10, bold=True, color=WHITE)
    text(s, x + 0.15, 1.95, 1.85, 0.5, h, size=14, bold=True, color=WHITE, line=0.95)
    text(s, x + 0.15, 2.5, 1.85, 0.7, b, size=11.5, color=WHITE, line=1.05)
text(s, 0.55, 3.55, 4.3, 0.35, "Quién lo usaría", size=14, bold=True, color=RED)
text(s, 0.55, 3.95, 4.3, 1.0, "Extensionistas del INTA o cooperativas hortícolas, que hoy buscan a mano en PDF de cientos de páginas.", size=12.5, color=MUTED, line=1.1)
text(s, 5.15, 3.55, 4.3, 0.35, "Qué falta para producción", size=14, bold=True, color=RED)
text(s, 5.15, 3.95, 4.3, 1.0, "Corpus más amplio y validación agronómica externa. Es un escenario propuesto, no probado con usuarios.", size=12.5, color=MUTED, line=1.1)
footer(s)

# 17 Conclusiones -------------------------------------------------------------------
s = new()
title(s, [("Tres ", False), ("aprendizajes", True)])
for i, (h, b) in enumerate([("El ranking no decide el producto", "BM25 sigue por evidencia: el reranker mejora el orden pero es demasiado lento."),
                            ("El verificador impone el contrato de citas", "Pero no demostró una mejora factual y duplica el costo."),
                            ("Una cita válida no es una respuesta completa", "Los 8 casos incompletos son omisiones.")]):
    y = 1.5 + i * 1.1
    text(s, 0.55, y, 0.6, 0.6, str(i + 1), size=30, color=RED, bold=True)
    text(s, 1.2, y, 4.0, 0.4, h, size=14, bold=True, line=1.0)
    text(s, 1.2, y + 0.5, 4.0, 0.6, b, size=11.5, color=MUTED, line=1.05)
rect(s, 5.5, 1.45, 3.95, 3.5, BLACK)
text(s, 5.7, 1.55, 3.6, 0.35, "Límites declarados", size=14, bold=True, color=WHITE)
text(s, 5.7, 2.0, 3.6, 2.9, ["Corpus piloto de 27 fragmentos", "Test cerrado", "Caché medida con una sola consulta", "Un dictamen por par en E2", "Sin BLEU/ROUGE (respuestas extractivas)", "Falta medir con carga real"], size=12, color=WHITE, line=1.05, after=6)
footer(s)

# 18 Referencias y cierre -----------------------------------------------------------
s = new(TIZA)
text(s, 0.55, 0.4, 4.0, 0.9, [[("¡Muchas ", {}), ("gracias!", {"bold": True})]], size=34, color=BLACK)
rect(s, 0.55, 1.2, 1.0, 0.045, RED)
text(s, 0.55, 1.4, 3.6, 0.3, "Gustavo Julián Rivas · PLN III · FIUBA", size=12.5, bold=True)
text(s, 0.55, 1.75, 3.6, 0.9, ["github.com/gusjrivas/", "PLN3_AgroRAG_GJR"], size=12, color=MUTED, line=1.05)
text(s, 0.55, 2.6, 3.6, 2.2, [[("En el repositorio", {"bold": True, "color": RED})], "docs/report.md · informe", "docs/evidence/ · evidencia", "data/manifest.json · corpus y hashes"], size=11, color=BLACK, line=1.1, after=3)
refs = [("BM25", "Robertson y Zaragoza (2009). Found. and Trends in IR 3(4)"),
        ("RRF", "Cormack, Clarke y Büttcher (2009). SIGIR"),
        ("RAG", "Lewis et al. (2020). arXiv:2005.11401 · Gao et al. (2023). arXiv:2312.10997"),
        ("Reranker", "Nogueira y Cho (2019). arXiv:1901.04085 · Chen et al. (2024). arXiv:2402.03216"),
        ("E5", "Wang et al. (2024). arXiv:2402.05672"),
        ("Garak", "Derczynski et al. (2024). arXiv:2406.11036"),
        ("Fuentes", "INTA 2008, 2020, 2022, 2024 · FAO Paper 56 (1998)"),
        ("Observabilidad", "opentelemetry.io · grafana.com/docs/opentelemetry/docker-lgtm")]
rect(s, 4.5, 0.4, 4.95, 4.7, WHITE)
text(s, 4.7, 0.5, 4.6, 0.3, "Referencias", size=14, bold=True, color=RED)
text(s, 4.7, 0.95, 4.6, 4.1, [[(a + "  ", {"bold": True, "color": DTEAL}), (b, {})] for a, b in refs], size=10.5, line=1.05, after=5)


# Notas del orador: se leen del guion (única fuente) ------------------------------------
import re
from pathlib import Path

guion = Path(__file__).with_name("guion-presentacion_V4.md").read_text(encoding="utf-8")
for block in re.split(r"^## ", guion, flags=re.M)[1:]:
    head, _, body = block.partition("\n")
    m = re.match(r"(\d+)", head)
    if not m:
        continue
    num = int(m.group(1))
    when = re.search(r"\(([^)]*)\)", head)
    prs.slides[num - 1].notes_slide.notes_text_frame.text = (when.group(1) + "\n\n" if when else "") + body.strip().split("\n---")[0].strip()

out = sys.argv[1] if len(sys.argv) > 1 else "agro-rag-presentacion_V4.pptx"
prs.save(out)
print("guardado", out, len(prs.slides), "diapositivas")
