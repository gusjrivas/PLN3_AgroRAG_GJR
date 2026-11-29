# Guion de la presentación de 15 minutos · AgroRAG V3

Guion para exponer `output/presentations/agro-rag-presentacion_V3-actualizado.pptx` (18 diapositivas, 15 minutos).
Cada bloque indica tiempo, qué mostrar y qué decir. El texto entre comillas es una propuesta para la exposición.
Las cifras de evaluación salen de `docs/report.md` y `docs/evidence/`. Los tiempos de la traza provienen de Tempo.

La exposición dura 15 minutos, con tres minutos de demo. Los tiempos coinciden con las notas del orador.
Si falta tiempo, resumir las diapositivas 8 y 10 en una frase.

---

## 1 · Portada (00:00–00:30)
**Mostrar:** título y subtítulo.
**Decir:** «Buenas tardes. Soy Gustavo Rivas y les presento AgroRAG: un asistente que responde sobre riego y
estrés hídrico en tomate y lechuga, pero solo cuando puede citar la página exacta de una fuente institucional.
Tiene dos agentes, recuperación híbrida y trazas con OpenTelemetry.»

## 2 · Qué pide la consigna y qué entregamos (00:30–01:00)
**Mostrar:** los ocho recuadros.
**Decir:** «Antes de entrar en detalle, el mapa. La consigna pide API funcional, al menos dos agentes con
comunicación dinámica, RAG con trazabilidad, seguridad, un flujo monitoreable, optimización de costo o latencia,
métricas de modelo, agentes y RAG, y calidad de preproducción. Cada una tiene su diapositiva y una fila en la
tabla de cumplimiento del informe. Dos opcionales los dejé afuera a propósito y lo declaro: el modelo CNN/ViT,
porque el dominio es textual, y la acción final automática.»

## 3 · Problema y contexto (01:00–02:00)
**Mostrar:** las tres columnas Cita, Aclara, Se abstiene.
**Decir:** «El usuario previsto es un técnico de extensión o un asesor hortícola que hoy busca la respuesta a mano
en PDF de cientos de páginas. El sistema hace tres cosas: cita fuente, página y pasaje; si falta cultivo, etapa o
región, pide aclaración sin llamar al modelo; y si el corpus no alcanza, dice evidencia insuficiente. No predice
riego ni prescribe litros de agua. En un dominio agronómico, una respuesta fluida pero sin respaldo es peor que
ninguna.»

## 4 · Corpus (02:00–02:45)
**Mostrar:** las cinco fuentes y el 27.
**Decir:** «El corpus piloto son 27 fragmentos revisados de cinco fuentes públicas: cuatro del INTA y la guía
FAO 56. Cada fragmento guarda página física e impresa. El repositorio versiona el manifiesto con hashes SHA-256 y
no redistribuye los PDF: si una descarga tiene otro hash, se rechaza. Las páginas escaneadas sin texto también se
rechazan; el OCR no se activa en silencio.»

## 5 · Arquitectura por capas (02:45–04:15)
**Mostrar:** el diagrama de capas, de arriba hacia abajo.
**Decir:** «La arquitectura es un monolito modular con puertos y adaptadores. Arriba, el usuario y Streamlit, que es
un proceso aparte y solo habla HTTP con la API: no importa agentes, índices ni SDK de modelos. La API FastAPI valida
la clave, el esquema y el tamaño, limita a dos las consultas activas y devuelve errores tipados. Debajo, la
aplicación y el dominio: el dominio son reglas puras de evidencia y cita, sin frameworks; la aplicación tiene el caso
de uso, los dos agentes y el presupuesto, y solo conoce *puertos*, es decir, contratos. Abajo están los adaptadores
intercambiables: SQLite, BM25, E5 con Pinecone, el reranker, OpenAI u Ollama, la auditoría y OpenTelemetry. El único
lugar donde se ensamblan es bootstrap, y import-linter lo verifica en cada pull request. Esto es lo que permite que
los componentes sean desacoplables, como pide la consigna.»

## 6 · Flujo de una consulta (04:15–05:30)
**Mostrar:** el diagrama de flujo; señalar los tres óvalos turquesa.
**Decir:** «Una consulta entra por POST /v1/query y se valida. Primero se chequea el contexto: si es insuficiente,
termina en `needs_clarification` sin gastar una llamada al modelo. Si no, se recupera: caché, y luego BM25 o los modos
semánticos. El investigador redacta afirmaciones con identificadores de evidencia, y el verificador las contrasta con
los pasajes originales. El verificador decide: aprobar, y sale una respuesta con fuente, página y pasaje; pedir una
revisión, que vuelve al investigador una sola vez; o terminar en aclaración o abstención. A la derecha, un fallo del
proveedor, un timeout o un contrato inválido es un error HTTP tipado: nunca se presenta como una respuesta
agronómica. Los óvalos turquesa son los spans de OpenTelemetry, que muestro enseguida.»

## 7 · Los dos agentes (05:30–06:30)
**Decir:** «Investigador y verificador tienen roles distintos y se comunican con salidas estructuradas. La
comunicación es dinámica porque el siguiente paso depende de la decisión del verificador, y hay retroalimentación,
pero con tope: una corrección como máximo, seis llamadas al modelo, doce mil tokens y sesenta segundos por consulta.
Ese tope evita bucles y hace el costo predecible.
Una aclaración honesta: en la evaluación real el verificador aprobó los 18 casos sin pedir revisión, así que el
camino de corrección está cubierto por pruebas automáticas, no por un caso real observado.»

## 8 · RAG híbrido y reuso docente (06:30–07:30)
**Decir:** «Del ejemplo docente adapté la configuración, BM25, Pinecone, la fusión RRF y el reranking, pero sin la
limpieza automática ni la creación de índices al arrancar, que ponen en riesgo datos activos. Los aportes propios son
la separación de fuente, página y pasaje, el manifiesto con hashes, los dos agentes con contrato de citas, el
presupuesto, la seguridad y la evaluación preregistrada. El stack es Python 3.12, FastAPI, Streamlit, SQLite,
multilingual-e5-small, Pinecone, bge-reranker y gpt-4o u Ollama. Pasaron 360 pruebas locales, Ruff, mypy e import-linter, y el
desarrollo siguió TDD.»

## 9 · OpenTelemetry y Grafana (07:30–08:30)
**Mostrar:** la tabla de tres mecanismos y la traza medida en Tempo.
**Decir:** «Los logs registran cada pedido HTTP y la auditoría guarda el resultado, el consumo y la caché.
OpenTelemetry envía trazas y métricas por OTLP/HTTP al Collector de Docker Compose. Grafana usa Tempo para abrir
una consulta individual y Prometheus para mostrar volumen, estados, latencia, caché y consumo. En esta consulta de
lechuga, el total fue 4,14 segundos. Recuperación ocupó 1,06 milisegundos, el investigador 2,89 segundos
y el verificador 1,24. Es una medición operativa de una consulta. La telemetría omite preguntas, respuestas,
pasajes y credenciales.»

## 10 · Seguridad (08:30–09:15)
**Decir:** «Controles: clave de acceso con roles, validación de entradas, cada cita se resuelve contra el catálogo,
el usuario no puede pedir URLs, hay límite de concurrencia y presupuesto, y errores redactados. Además evalué
adversarialmente con Garak 0.17.0 sobre la candidata `d38814b4`: API key, Base64 y prompt injection, 32 respuestas
reales cada una, sin detecciones; y quince alertas DAN que revisé a mano y resultaron falsos positivos. Esto no
certifica todos los ataques ni versiones posteriores.»

## 11 · Demo (09:15–12:15)
**Preparación previa:** levantar el Compose de observabilidad según `docs/run-containerized.md`. Dejar
Streamlit y **AgroRAG local** abiertos. En Grafana, seleccionar los últimos 30 minutos.
1. **Respuesta verificada** → «¿Cuándo es crítico evitar la falta de agua en tomate?». Expandir la cita para
   mostrar la fuente, la edición, la página y el pasaje.
2. **Grafana** → abrir la traza de `POST /v1/query` cuando aparezca en **Trazas recientes de consultas**.
   Mostrar `retrieval`, `researcher` y `verifier`. Repetir la pregunta con el mismo cultivo y los mismos filtros.
   Después del refresco, mostrar el acierto en **Caché de recuperaciones**. Si el intervalo de exportación demora
   la traza nueva, abrir una traza del ensayo e identificarla como evidencia previa.
   Mostrar **Tokens de entrada y salida** y **Costo estimado de tokens**. Como referencia, otra consulta
   registró 4.025 tokens de entrada, 107 de salida y USD 0,01113 estimados con las tarifas base de GPT-4o.
3. **Aclaración** → «Hace mucho calor, ¿debería cambiar el riego?». Pide cultivo, etapa y región; no recomienda nada.
4. **Abstención** (si hay tiempo) → «¿Va a llover mañana en mi lote?». Evidencia insuficiente.

**Si falla el proveedor:** mostrar el error tipado y seguir con exploración léxica. Un respaldo grabado debe
presentarse como grabación, nunca como ejecución en vivo.

## 12 · Evaluación: modelo, agentes y RAG (12:15–13:15)
**Decir:** «El protocolo se definió antes de medir: 60 casos, 36 respondibles, 12 sin soporte y 12 adversariales,
con split agrupado 30 y 30, y el test permanece cerrado. Mido las tres dimensiones de la consigna. Modelo: latencia,
tokens y costo, y soporte factual y citas por revisión humana. Agentes: decisión del verificador, revisiones, matriz de
estados y costo del diálogo. RAG: precisión, recall, hit, MRR, nDCG y tiempo de recuperación. Dos precisiones de
honestidad: no usé BLEU ni ROUGE, porque las respuestas son afirmaciones extractivas con cita y el solapamiento de
n-gramas no mide si el pasaje las respalda; y la redundancia de búsquedas está acotada por el presupuesto pero no la
medí como métrica separada.»

## 13 · E1: recuperación (13:15–13:50)
**Decir:** «En los 18 casos respondibles de dev: BM25 tiene Recall@20 de 0,944 y 0,24 milisegundos de p95. Hybrid RRF
llega a 0,972. El reranker ordena mejor, con MRR de 0,926, pero tarda 47 segundos en el percentil 95, solo
recuperando. Un corpus chico en español técnico hace que BM25 sea muy competitivo. Por eso la API pública sigue en BM25.
Fue una decisión por evidencia, no una omisión.»

## 14 · E2 y E3: costo y latencia (13:50–14:15)
**Decir:** «El verificador duplica el costo, de 0,006 a 0,010 dólares por consulta, y la mediana de latencia sube 62 %,
de 1,77 a 2,87 segundos. Aprobó los 18 casos y cambió el texto de cinco. La revisión humana dio 12 PASS y 6 FAIL con un
dictamen por par, así que no puedo atribuirle una mejora causal. La caché de recuperación bajó la mediana 156
milisegundos en una consulta; no ahorra tokens porque guarda la recuperación y no la generación. Esas son las
optimizaciones que pide la consigna: caché, presupuesto por consulta, BM25 por defecto y salida temprana sin llamar al
modelo. Gasto real de toda la evaluación: 33 centavos de dólar.»

## 15 · Resultados globales (14:15–14:30)
**Decir:** «En el benchmark congelado el sistema acertó el estado en los 60 casos, y 49 pasaron en contenido y citas. En
la aceptación complementaria de 27 casos hubo 19 conformes y 8 incompletos. Los ocho son omisiones, como el caso P17:
informa 0,9 dS/m pero omite el efecto a 1,4. Una cita válida no garantiza una respuesta completa. Aclaro que no
sumo estas dos campañas.»

## 16 · Contexto real (14:30–14:50)
**Decir:** «¿Cómo se aplicaría? Un extensionista del INTA o de una cooperativa, por ejemplo en el Oasis Norte de
Mendoza, pregunta en lenguaje natural y recibe la respuesta con la cita de la página para mostrar al productor. Si falta
contexto, aclara; si no hay bibliografía, se abstiene. Cuesta alrededor de un centavo y tarda unos tres segundos por
consulta, con trazas y auditoría. Para producción faltan un corpus más amplio, validación agronómica externa, un segundo
anotador humano y la promoción formal de V2. Es un escenario propuesto, no validado con usuarios.»

## 17 · Conclusiones y límites (14:50–15:00)
**Decir:** «Tres aprendizajes: el ranking no decide el producto; el verificador impone un contrato de citas pero no
demostró mejora factual; y una cita válida no es una respuesta completa. Límites declarados: test cerrado, E3 con una
sola consulta, dictamen E2 único por par, ocho respuestas incompletas, sin BLEU/ROUGE y corpus piloto. Grafana
quedó verificado con pocas consultas locales. Falta medir con carga representativa y definir retención y alertas.
Usé asistentes de IA para desarrollar y lo declaro. La responsabilidad es mía.»

## 18 · Cierre y preguntas (15:00)
**Decir:** «Muchas gracias. El código, el informe y la evidencia están en el repositorio. Quedo a disposición para
preguntas.»

---

## Preguntas esperables
- **¿Qué aporta el verificador?** Impone el contrato de claims y citas y permite una revisión acotada; la evidencia
  disponible no demuestra mejora factual causal y duplica el costo.
- **¿Por qué BM25 sigue activo?** El reranker tuvo p95 de 47 s solo en recuperación; BM25 iguala al reranker en
  Hit@5 y Precision@5 en este corpus. La comparación se limitó a dev.
- **¿Para qué sirve OpenTelemetry acá?** Instrumenta las etapas y exporta por OTLP al Collector.
  En Grafana se puede abrir una consulta en Tempo y comprobar sus resultados agregados y el uso de caché en Prometheus.
- **¿Por qué no BLEU/ROUGE?** Las respuestas son extractivas con cita; el solapamiento de n-gramas no mide soporte. Se
  mide soporte factual y citas contra el pasaje. Se podría agregar similitud semántica como complemento.
- **¿Por qué fallaron ocho casos si tienen cita?** La cita respalda lo dicho pero no garantiza que estén todas las
  afirmaciones requeridas (omisiones, p. ej. P17).
- **¿Garak aprobó?** La cobertura quedó completa y sin hallazgos confirmados para la candidata evaluada; no certifica
  todos los ataques ni versiones posteriores.
- **¿Es individual o grupal?** Individual; la modalidad debe confirmarse con la cátedra.
- **¿Qué falta?** Ensayo, verificación del commit final, promoción formal de V2, corpus mayor y segundo anotador.
