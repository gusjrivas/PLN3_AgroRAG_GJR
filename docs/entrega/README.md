# Entrega para la cátedra: informe y presentación (V4, versión final)

Material de entrega de PLN III. **La versión vigente es la V4.** La entrega consiste en el informe en PDF, la
presentación y el enlace al repositorio. Las cifras salen de `docs/report.md` y `docs/evidence/`. El orden sigue la
consigna (Clase 1, pp. 4-5 y 11): objetivo, arquitectura, implementación, evaluación de modelo, agentes y RAG,
resultados, aplicación en un contexto real y conclusiones.

| Pieza | Archivo vigente (V4) |
|---|---|
| Informe técnico (PDF, 18 páginas) | `output/pdf/agro-rag-informe_V4.pdf` |
| Presentación de 15 minutos (PPTX, 19 diapositivas) | `output/presentations/agro-rag-presentacion_V4.pptx` |
| Guion de la exposición (también en las notas del orador) | `docs/entrega/guion-presentacion_V4.md` |
| Fuente HTML del informe | `docs/entrega/informe-tecnico_V4.template.html` (el generador produce `informe-tecnico_V4.html`) |
| Capturas de la aplicación y de Grafana | `docs/entrega/capturas/` |
| Generadores | `build_informe_v4.py`, `build_deck_v4.py`, `figuras_v3.py` (figuras compartidas) |

Las versiones anteriores no son vigentes y no se versionan; se conservan solo en local.

## Regenerar

```powershell
# Informe: requiere Chrome o Edge y conexión para cargar DM Sans (sin conexión usa Segoe UI/Arial)
python docs/entrega/build_informe_v4.py output/pdf/agro-rag-informe_V4.pdf

# Presentación (las notas del orador se leen de guion-presentacion_V4.md)
pip install python-pptx
python docs/entrega/build_deck_v4.py output/presentations/agro-rag-presentacion_V4.pptx
```

## Qué incluye la V4

- **Presentación simplificada:** una idea por diapositiva, explicación de BM25, vectores, RRF y reranker, y capturas
  reales de la aplicación y de Grafana (traza y tablero).
- **Informe:** mismas cifras que la presentación, explicación de los métodos de recuperación (sección 3.1), figuras
  5 a 9 y 11 con capturas reales (traza con spans, tablero con caché y costo, modo Explorar fuentes y abstención) y
  referencias técnicas ampliadas (sección 11).
- **Coherencia:** los números de la presentación coinciden con el informe salvo redondeos (por ejemplo, 216 ms frente a
  215,98 ms).

## Pendientes

Ensayo de la exposición con la demo local (solo OpenAI) y envío a los docentes, que requiere autorización expresa.
