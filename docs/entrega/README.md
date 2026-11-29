# Entrega para la cátedra: informe y presentación (V3, última versión)

Material de entrega de PLN III. **La versión vigente es la V3** (tercera versión de informe y presentación).
Las cifras salen de `docs/report.md` y `docs/evidence/`. La V3 sigue el orden de la consigna
(Clase 1, pp. 4-5 y 11), incluye arquitectura con diagramas, OpenTelemetry y una tabla de cumplimiento.

| Pieza | Archivo vigente (V3) |
|---|---|
| Informe técnico (PDF, 15 páginas) | `output/pdf/agro-rag-informe_V3-actualizado.pdf` |
| Presentación de 15 minutos (PPTX, 18 diapositivas) | `output/presentations/agro-rag-presentacion_V3-actualizado.pptx` |
| Guion detallado de la exposición | `docs/entrega/guion-presentacion_V3.md` |
| Fuente HTML del informe | `docs/entrega/informe-tecnico_V3.template.html` (el generador produce `informe-tecnico_V3.html`) |
| Generadores | `build_informe_v3.py`, `figuras_v3.py`, `build_deck_v3.py` |

Versiones anteriores (V2 y los `_V3` sin `-actualizado`, que conservan el corte previo a Grafana y a la
métrica de tokens) no son vigentes: se conservan sólo en local y no se versionan. Los entregables vigentes se
generaron a partir de los fuentes de esta carpeta (informe de 15 páginas, presentación de 18 diapositivas).

## Regenerar

```powershell
# Informe: requiere Chrome o Edge y conexión para cargar DM Sans (sin conexión usa Segoe UI/Arial)
python docs/entrega/build_informe_v3.py output/pdf/agro-rag-informe_V3-actualizado.pdf

# Presentación
pip install python-pptx
python docs/entrega/build_deck_v3.py output/presentations/agro-rag-presentacion_V3-actualizado.pptx
```

## Qué cambió respecto de la V2

- **Consigna:** nueva tabla de cumplimiento y orden idéntico al pedido (objetivo, arquitectura con diagrama de flujo y
  componentes, implementación, evaluación de modelo/agentes/RAG, resultados y ejemplos, conclusiones, planificación).
- **Arquitectura:** cinco figuras (capas, flujo con los dos agentes, ingesta, despliegue, trazas) tanto en el informe
  como en la presentación.
- **OpenTelemetry y Grafana:** sección 2.5, traza medida en Tempo, tablero local, prueba de caché y guion de demostración. La integración se incorporó en el PR #62.
- **Evaluación:** E1 completa (P@5, Hit@5, Recall, MRR, nDCG, p95), costo por consulta, mapa de métricas frente a la
  consigna y declaración explícita de lo no medido (BLEU/ROUGE, redundancia de búsquedas).
- **Contexto real:** escenario de uso y qué falta para producción, como pide la consigna para la exposición.
- **Diseño:** informe con portada, numeración y figuras vectoriales; presentación con diagramas nativos editables.

## Pendientes que siguen abiertos

Fecha calendario de Teoría 7 y modalidad (individual o grupal), ensayo de la exposición, verificación del commit
final de entrega y envío a los docentes, que requiere autorización expresa.
