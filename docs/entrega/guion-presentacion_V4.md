# Guion de la presentación de 15 minutos · AgroRAG

Guion para exponer `output/presentations/agro-rag-presentacion_V4.pptx` (19 diapositivas, 15 minutos).
Está escrito para decirse en voz alta, con frases cortas. Cada bloque indica el tiempo; el mismo texto está en las
notas del orador de cada diapositiva. Las cifras salen de `docs/report.md` y `docs/evidence/`; los tiempos de la traza
provienen de Tempo. Si falta tiempo, resumir las diapositivas 11 y 16 en una frase.

---

## 1 · Portada (00:00–00:25)
**Decir:** «Buenas tardes. Soy Gustavo Rivas y les presento AgroRAG. Es un asistente que responde preguntas sobre
riego y estrés hídrico en tomate y lechuga, pero con una condición: solo responde cuando puede citar la página exacta
de una fuente institucional. Si no puede, lo dice. En quince minutos les cuento cómo está hecho, cómo lo medí y qué
aprendí.»

## 2 · Qué pide la consigna y cómo se cumple (00:25–00:55)
**Decir:** «Primero, el mapa. La consigna pide una API funcional, al menos dos agentes que se comuniquen de forma
dinámica, un RAG con trazabilidad, seguridad, un flujo monitoreable, optimización de costo o latencia, métricas de
modelo, agentes y RAG, y calidad de preproducción. Cada punto tiene su diapositiva y una fila en la tabla de
cumplimiento del informe. Dos opcionales los dejé afuera a propósito: el modelo de visión, porque el dominio es textual,
y la acción final automática.»

## 3 · Problema (00:55–01:35)
**Decir:** «El usuario previsto es un técnico de extensión o un asesor hortícola, que hoy busca la respuesta a mano en
PDF de cientos de páginas. Necesita la cita exacta. Entonces el sistema hace tres cosas. Primero, cita: cada afirmación
trae fuente, página y pasaje. Segundo, aclara: si falta el cultivo o la etapa, pregunta antes de responder. Y tercero,
se abstiene: si el corpus no alcanza, dice que no hay evidencia suficiente. No predice riego ni prescribe litros de
agua. En un dominio agronómico, una respuesta fluida pero sin respaldo es peor que ninguna.»

## 4 · Corpus (01:35–02:00)
**Decir:** «El corpus es piloto: 27 fragmentos revisados, de cinco fuentes públicas. Cuatro son del INTA, sobre huerta,
riego hortícola, lechuga y tomate, y una es la guía FAO 56 de evapotranspiración. Cada fragmento guarda su página física
y su página impresa. El repositorio versiona un manifiesto con el hash SHA-256 de cada fuente: si una descarga viene con
otro hash, se rechaza. Así el corpus no cambia en silencio, y no redistribuyo los PDF.»

## 5 · Arquitectura (02:00–03:10)
**Mostrar:** las cuatro bandas, de arriba hacia abajo.
**Decir:** «La arquitectura es un monolito modular con puertos y adaptadores. Arriba, la interfaz de Streamlit, que es un
proceso aparte y solo habla HTTP con la API; no conoce agentes ni índices. Después la API, con FastAPI: valida la clave,
el esquema y el tamaño, y deja pasar como máximo dos consultas activas. En el núcleo están el dominio, que son reglas
puras de evidencia y cita, los dos agentes y el presupuesto. Ese núcleo no sabe qué base de datos ni qué modelo se usa:
solo conoce contratos, que llamamos puertos. Y abajo están los adaptadores, que se pueden cambiar sin tocar el núcleo:
SQLite, BM25, E5 con Pinecone, el reranker, OpenAI y OpenTelemetry. Un único módulo, bootstrap, los ensambla, y la
herramienta import-linter verifica en cada pull request que nadie rompa esas fronteras. Eso es lo que la consigna llama
componentes desacoplables.»

## 6 · Flujo de una consulta (03:10–04:05)
**Mostrar:** la fila de seis pasos y las tres etiquetas turquesa.
**Decir:** «Así viaja una consulta. Entra por POST /v1/query y primero se pregunta si hay contexto suficiente. Si falta
el cultivo o la etapa, termina ahí con una aclaración y ni siquiera se llama al modelo. Si hay contexto, se recupera:
primero se mira la caché y después se busca. El investigador redacta afirmaciones, cada una con el identificador de su
evidencia, y el verificador las contrasta con el texto original. Si todo está bien, sale la respuesta con fuente y
página. Si no, el verificador puede pedir una revisión, una sola vez, y después aclara o se abstiene. Las etiquetas
turquesa son los tramos que mide OpenTelemetry. Y algo importante: si el proveedor falla, devuelvo un error HTTP tipado.
Un fallo técnico nunca se presenta como si fuera una respuesta agronómica.»

## 7 · Cómo busca: BM25, vectores, RRF y reranker (04:05–05:35)
**Mostrar:** las cuatro tarjetas, de izquierda a derecha.
**Decir:** «Esta es la parte técnica central, así que la explico con calma. Buscar es encontrar, entre los 27 fragmentos,
los que sirven para la pregunta. Hay cuatro herramientas.
La primera es BM25. Es un método clásico de búsqueda por palabras: puntúa cada fragmento según cuántas veces aparecen
los términos de la pregunta, pero da más peso a las palabras poco frecuentes y no deja que un texto largo gane solo por
repetir. Es rapidísimo y muy bueno cuando la pregunta usa términos técnicos, como "cuajado" o "dS/m".
La segunda son los vectores. El modelo E5 convierte la pregunta y cada fragmento en una lista de números, un vector, y
los que quedan más cerca tienen un significado parecido, aunque no compartan palabras. Eso resuelve sinónimos y
paráfrasis, y se guarda en Pinecone.
La tercera es RRF, fusión por rango recíproco. Toma el ranking de BM25 y el de vectores, y le da más puntos a lo que
cada uno ubica arriba. No necesita entrenar nada y suele ser más robusto que cualquiera de los dos solos.
La cuarta es el reranker. Hasta ahora cada fragmento se puntuó por separado. El reranker es un modelo, bge-reranker,
que lee la pregunta y el fragmento juntos y los reordena. Es más preciso, pero mucho más lento.
La decisión final la tomé midiendo, como van a ver en la diapositiva 14: la API usa BM25 por defecto. Esta parte la
adapté del ejemplo docente, Teoria1, Codigo, RAG, sin su limpieza automática ni la creación de índices al arrancar,
porque pone en riesgo datos activos.»

## 8 · Los dos agentes (05:35–06:15)
**Decir:** «Los dos agentes tienen roles distintos. El investigador lee los pasajes y redacta afirmaciones, cada una con
el identificador de su evidencia. El verificador no confía en él: contrasta cada afirmación con el pasaje original y
decide entre aprobar, revisar, aclarar o abstenerse. La comunicación es dinámica porque el siguiente paso depende de esa
decisión. Y hay retroalimentación, pero con tope: una corrección como máximo, seis llamadas al modelo y sesenta segundos
por consulta, para evitar bucles y mantener el costo predecible. Una aclaración honesta: en la evaluación real el
verificador aprobó los 18 casos sin pedir revisión. El camino de corrección está cubierto por pruebas automáticas, pero
no lo vi ocurrir en un caso real.»

## 9 · OpenTelemetry: una traza por consulta (06:15–06:50)
**Mostrar:** la captura de la traza en Grafana, con sus tres tramos.
**Decir:** «Para monitorear el flujo uso OpenTelemetry. Cada consulta deja una traza, con un tramo por etapa, que se
envía a un Collector y se abre en Grafana con Tempo. Esta es una consulta real respondida. Duró 3,47 segundos en total:
la recuperación tardó 174 microsegundos, el investigador 2,65 segundos y el verificador 823 milisegundos. O sea que casi
todo el tiempo es del modelo de lenguaje, y no de la búsqueda. La telemetría nunca incluye preguntas, respuestas ni
credenciales.»

## 10 · Grafana: el tablero (06:50–07:20)
**Mostrar:** la captura del tablero y señalar cada panel.
**Decir:** «Además de las trazas, Grafana tiene un tablero con las métricas de Prometheus. Arriba, los estados HTTP y la
latencia p50 y p95. Después, los resultados de consulta, respondida o aclaración, y los aciertos de la caché de
recuperación. Abajo, los tokens de entrada y salida por agente y el costo estimado, calculado con tarifas que se
configuran en el propio tablero. Y la tabla de trazas recientes: con un clic se abre la traza de cada consulta.»

## 11 · Seguridad (07:20–07:50)
**Decir:** «Los controles son: clave de acceso con roles, validación de entradas, cada cita se resuelve contra el
catálogo, el usuario no puede pedir URLs, y hay límites de concurrencia y de presupuesto. Además hice una evaluación
adversarial con Garak, una herramienta de pruebas de seguridad para modelos de lenguaje. En prompt injection, Base64 y
fuga de clave de API, 32 respuestas cada una, sin detecciones. Y quince alertas de tipo DAN, que revisé a mano y
resultaron falsos positivos. Esto no certifica todos los ataques posibles.»

## 12 · Demo (07:50–10:50)
**Preparación previa:** levantar el Compose de observabilidad según `docs/run-containerized.md`. Dejar Streamlit y
Grafana abiertos, con los últimos 30 minutos seleccionados.
**Mostrar:** las capturas son de respaldo; en vivo se usan Streamlit y Grafana.
**Decir:** «Paso a la demo. Primero, una pregunta que el corpus sí cubre: ¿cuándo es crítico evitar la falta de agua en
tomate? La respuesta trae la cita; la abro y se ve la fuente, la edición, la página y el pasaje. Ahora voy a Grafana y
abro la traza de esta consulta: se ven la recuperación, el investigador y el verificador. Repito la misma pregunta y en
el panel de caché se ve el acierto. También muestro los tokens y el costo estimado. Segunda consulta: "hace mucho calor,
¿debería cambiar el riego?". Falta el cultivo y la etapa, así que pide aclaración y no recomienda nada. Tercera, si hay
tiempo: "¿va a llover mañana en mi lote?". Está fuera del corpus, así que se abstiene.»
**Si falla el proveedor:** mostrar el error tipado y decir que es el comportamiento diseñado. Un respaldo grabado debe
presentarse como grabación, nunca como ejecución en vivo.

## 13 · Evaluación (10:50–11:35)
**Decir:** «La evaluación sigue las tres dimensiones de la consigna. El protocolo lo definí antes de medir: 60 casos, de
los cuales 36 tienen respuesta, 12 no tienen soporte en el corpus y 12 son adversariales, divididos en 30 de desarrollo y
30 de test, y el test sigue cerrado. Del modelo mido latencia, tokens, costo, y revisión humana de soporte y citas. De
los agentes, la decisión del verificador y el costo del diálogo. Del RAG, recall, MRR, nDCG y tiempo de recuperación.
Hay tres experimentos: E1 compara los modos de búsqueda, E2 compara con y sin verificador, y E3 mide la caché. No usé
BLEU ni ROUGE porque las respuestas son afirmaciones extractivas con cita; lo que importa es si el pasaje las respalda,
no cuántas palabras coinciden.»

## 14 · E1: el reranker (11:35–12:20)
**Decir:** «E1, sobre los 18 casos de desarrollo con respuesta. Recall@20 mide qué parte de los fragmentos relevantes
aparece entre los primeros 20; MRR mide qué tan arriba queda el primero correcto. BM25 tiene un recall de 0,944 y
responde en 0,24 milisegundos. Combinarlo con vectores lo sube a 0,972. El reranker ordena mejor, con un MRR de 0,926,
pero tarda 47 segundos en el percentil 95, solo en recuperar. Un corpus chico en español técnico hace que BM25 sea muy
competitivo. Por eso la API sigue en BM25: fue una decisión por evidencia, no una omisión.»

## 15 · E2 y E3: costo y latencia (12:20–13:05)
**Decir:** «El verificador duplica el costo: de 0,006 a 0,010 dólares por consulta, y la mediana de latencia sube 62 %,
de 1,77 a 2,87 segundos. Aprobó los 18 casos y cambió el texto de cinco. La revisión humana dio 12 aprobados y 6
fallados, pero con un solo dictamen por par, así que no puedo atribuirle una mejora. La caché de recuperación bajó la
mediana unos 156 milisegundos; no ahorra tokens porque guarda la búsqueda, no la generación. Las optimizaciones que pide
la consigna son: caché, presupuesto por consulta, BM25 por defecto y salida temprana sin llamar al modelo. El gasto de
toda la evaluación fue de 33 centavos de dólar.»

## 16 · Resultados globales (13:05–13:35)
**Decir:** «En el benchmark congelado, el sistema acertó el estado en los 60 casos, y 49 pasaron en contenido y citas. En
la aceptación complementaria de 27 casos hubo 19 conformes y 8 incompletos. Los ocho son omisiones. Por ejemplo, el caso
P17 informa 0,9 dS/m de salinidad pero omite el efecto a 1,4. Es decir: una cita válida no garantiza una respuesta
completa. Aclaro que no sumo las dos campañas. La revisión de los 27 casos la hice yo, sin segundo anotador.»

## 17 · Contexto real (13:35–14:05)
**Decir:** «¿Cómo se aplicaría? Un extensionista del INTA o de una cooperativa hortícola pregunta en lenguaje natural y
recibe la respuesta con la página, para mostrarla al productor. Si falta contexto, aclara; si no hay bibliografía, se
abstiene. Cuesta alrededor de un centavo y tarda unos tres segundos por consulta, con trazas y auditoría. Para llevarlo
a producción faltan un corpus más amplio y una validación agronómica externa. Es un escenario propuesto, no probado con
usuarios.»

## 18 · Conclusiones (14:05–14:45)
**Decir:** «Me llevo tres aprendizajes. Uno: el ranking no decide el producto; el reranker mejora el orden, pero era
demasiado lento, y BM25 sigue por evidencia. Dos: el verificador impone un contrato de citas, pero no demostró una mejora
factual y duplica el costo. Tres: una cita válida no es una respuesta completa. Los límites quedan declarados: corpus
piloto, test cerrado, caché medida con una sola consulta, un dictamen por par y falta medir con carga real.»

## 19 · Referencias y cierre (14:45–15:00)
**Decir:** «Muchas gracias. El código, el informe y la evidencia están en el repositorio, y en esta diapositiva dejo las
referencias técnicas por si quieren consultarlas. Quedo a disposición para preguntas.»

---

## Referencias para consulta de los profesores

**Del proyecto**
- Repositorio: https://github.com/gusjrivas/PLN3_AgroRAG_GJR
- Informe técnico: `docs/report.md` · evidencia: `docs/evidence/` (por ejemplo `docs/evidence/tdd/EVA-02-budgeted-live.md`)
- Corpus y hashes: `data/manifest.json` · arquitectura: `docs/architecture.md`
- Código docente reutilizado: `Teoria1/Codigo/RAG` del repositorio de la cátedra (commit 1f4cdbb)

**Técnicas usadas**
- BM25: Robertson, S. y Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*. Foundations and
  Trends in Information Retrieval, 3(4), 333–389.
- RRF: Cormack, G., Clarke, C. y Büttcher, S. (2009). *Reciprocal Rank Fusion outperforms Condorcet and individual Rank
  Learning Methods*. SIGIR 2009.
- RAG: Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. arXiv:2005.11401.
  Panorama: Gao, Y. et al. (2023). *Retrieval-Augmented Generation for Large Language Models: A Survey*. arXiv:2312.10997.
- Reranking con cross-encoder: Nogueira, R. y Cho, K. (2019). *Passage Re-ranking with BERT*. arXiv:1901.04085.
  Modelo usado: BAAI/bge-reranker-v2-m3 (Chen, J. et al., 2024, *BGE M3-Embedding*, arXiv:2402.03216),
  https://huggingface.co/BAAI/bge-reranker-v2-m3
- Embeddings: Wang, L. et al. (2024). *Multilingual E5 Text Embeddings: A Technical Report*. arXiv:2402.05672.
  Modelo usado: https://huggingface.co/intfloat/multilingual-e5-small
- Garak: Derczynski, L. et al. (2024). *garak: A Framework for Security Probing Large Language Models*. arXiv:2406.11036.
- OpenTelemetry (Python): https://opentelemetry.io/docs/languages/python/exporters/ ·
  Grafana LGTM: https://grafana.com/docs/opentelemetry/docker-lgtm/

**Fuentes del corpus**
- Goites, E. D. (2008). *Manual de cultivos para la huerta orgánica familiar*. INTA.
- Allen, R. G., Pereira, L. S., Raes, D. y Smith, M. (1998). *Crop evapotranspiration*. FAO Irrigation and Drainage Paper 56.
- INTA: *Riego hortícola* (2024), *Cultivo de lechuga* (2022) y *Cultivo de tomate* (2020).

---

## Preguntas esperables
- **¿Qué es BM25 en una frase?** Un ranking por palabras: cuenta los términos de la pregunta en cada fragmento, pesa más
  los poco frecuentes y normaliza por el largo del texto.
- **¿Qué es un reranker?** Un modelo (cross-encoder) que lee pregunta y fragmento juntos y reordena los candidatos. Es más
  preciso que puntuar por separado, pero cuesta una pasada del modelo por candidato.
- **¿Por qué BM25 sigue activo?** El reranker tuvo p95 de 47 s solo en recuperación; con este corpus BM25 iguala al
  reranker en Hit@5 y Precision@5. La comparación se limitó a dev.
- **¿Qué aporta el verificador?** Impone el contrato de afirmaciones y citas y permite una revisión acotada; la evidencia
  disponible no demuestra mejora factual causal y duplica el costo.
- **¿Para qué sirve OpenTelemetry acá?** Instrumenta las etapas y exporta por OTLP al Collector; en Grafana se abre una
  consulta en Tempo y se ve el agregado y el uso de caché en Prometheus.
- **¿Por qué no BLEU/ROUGE?** Las respuestas son extractivas con cita; el solapamiento de n-gramas no mide soporte. Se mide
  soporte factual y citas contra el pasaje.
- **¿Por qué fallaron ocho casos si tienen cita?** La cita respalda lo dicho, pero no garantiza que estén todas las
  afirmaciones requeridas (omisiones, por ejemplo P17).
- **¿Garak aprobó?** Cobertura completa y sin hallazgos confirmados para la candidata evaluada; no certifica todos los
  ataques ni versiones posteriores.
- **¿Es individual o grupal?** Individual.
- **¿Qué falta?** Corpus mayor, validación agronómica externa y segundo anotador humano.
