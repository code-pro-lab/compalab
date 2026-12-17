# 0002 · Chat por streaming (SSE) y datos en memoria

- **Fecha:** 2026-12-17
- **Issue:** #32 «Server FastAPI y chat con streaming»

## Contexto

El issue pide conversar con los compañeros y que la respuesta llegue de a partes. Todavía no
hay base de datos (#33 la trae) ni se quieren sumar dependencias para el streaming.

## Decisión

- `POST /api/chat` responde `text/event-stream` (SSE) con eventos `token`, `done` y `error`,
  usando `StreamingResponse` de Starlette.
- El cliente de IA expone `chat_stream`: contra Ollama real lee el NDJSON con `stream=true` y
  emite `message.content`; con `IA_FAKE_RESPONSES` parte la respuesta fija en palabras con una
  pausa entre cada una.
- El chat pide `think=False` al core: los compañeros usan `max_tokens` cortos y el
  razonamiento los agotaría antes de responder. Un stream que termina sin contenido se
  informa como `502` «El core de IA no devolvió contenido».
- Los eventos SSE se serializan en UTF-8 (`ensure_ascii=False`): los acentos llegan tal cual
  a `curl` o Swagger.
- Compañeros y conversaciones se siembran en memoria; el historial es
  `dict[int, list[ChatMessage]]` por conversación, sin persistencia.
- Se pide el **primer token** antes de crear la respuesta: si la IA falla ahí, el endpoint
  puede contestar con el status correcto (`400`, `404`, `409`, `502`, `503`, `504`). Los
  errores posteriores van como evento `error`.
- El turno (mensaje del usuario + respuesta) se guarda recién cuando el stream termina bien.

## Motivo

- SSE es texto sobre HTTP: se consume con `curl` o `EventSource` y no necesita dependencias
  nuevas.
- El prefetch del primer token evita un `200` con un stream vacío cuando en realidad la IA
  estaba caída o tardando.
- Los datos en memoria permiten trabajar chat y front sin esperar el modelo de datos de #33;
  el repositorio queda detrás de una interfaz chica para migrarlo a SQL después.

## Alternativas consideradas

- **WebSockets**: bidireccional de más para un chat de pedido/respuesta, y más difícil de
  testear.
- **Devolver el JSON completo**: más simple, pero no cumple que la respuesta llegue de a
  partes.
- **Guardar el turno antes de streamear**: dejaría en el historial una respuesta que el
  usuario nunca terminó de recibir.

## Consecuencias

- El historial se pierde al reiniciar y no hay bloqueo entre requests concurrentes: aceptado
  hasta #33.
- Un error a mitad del stream ya no puede cambiar el status HTTP; se informa como evento SSE
  `error`.
- Cuando #33 agregue la base de datos, cambia `repository.py` (y la siembra) sin tocar el
  router ni el service.
