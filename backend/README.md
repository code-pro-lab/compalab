# Backend

API en FastAPI. Es la única parte que habla con la IA local (Ollama). Los comandos para
levantarla están en el [README general](../README.md).

- [Arquitectura](docs/arquitectura.md): leela antes de agregar un módulo.
- [Decisiones](docs/decisiones)

## Configuración

Va en `backend/.env`, que no se versiona.

| Variable | Uso |
|---|---|
| `IA_BASE_URL` | URL de Ollama |
| `IA_DEFAULT_MODEL` | Modelo por defecto |
| `IA_FAKE_RESPONSES` | Respuestas fijas, para trabajar sin la IA |
| `MAX_CONTEXT_MESSAGES` | Mensajes de contexto que se conservan |
| `JWT_SECRET` | Clave para firmar sesiones (todavía sin uso) |
| `SERVER_PORT` | Todavía sin uso: el puerto 8000 está fijo en los comandos |

## API

Todo vive bajo `/api` (el detalle interactivo está en `/api/docs`):

| Método y ruta | Qué hace |
|---|---|
| `GET /api/health` | Estado del server y del core de IA |
| `GET /api/modelos` | Modelos que expone el core de IA |
| `POST /api/chat` | Conversa con un compañero y responde por streaming (SSE) |

```bash
# estado (503 con {"status":"ok","ia":"error"} si el core de IA no responde)
curl http://localhost:8000/api/health
# {"status":"ok","ia":"ok"}

# modelos disponibles (lista vacía es válida)
curl http://localhost:8000/api/modelos
# {"modelos":["qwen3.5:4b"]}

# chat por streaming: -N desactiva el buffer de curl
curl -N -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": 1, "message": "Hola, ¿quién sos?"}'
```

La respuesta del chat es `text/event-stream` con eventos `token` (cada fragmento), `done` al
terminar y `error` si la IA se corta a mitad de la respuesta. Antes de abrir el stream, los
errores vuelven como JSON: `400` mensaje vacío, `404` conversación inexistente, `409`
compañero inactivo y `502`/`503`/`504` si el core de IA responde mal, no está o tarda
demasiado.

Hasta #33 no hay base de datos: los compañeros de ejemplo y el historial viven en memoria y
se pierden al reiniciar el server. Conversaciones sembradas: `1 → Lucía`, `2 → Tomás` y
`3 → Nina` (inactiva, responde `409`). A la IA se le mandan los últimos
`MAX_CONTEXT_MESSAGES` mensajes de la conversación. El detalle está en la
[decisión 0002](docs/decisiones/0002-chat-streaming-datos-en-memoria.md).

## Probar la IA

Desde la raíz:

```bash
uv --directory backend run python -m scripts.check_ia "Hola, ¿quién sos?"
```

- **No conecta con `localhost:11434`**: Ollama no está corriendo, ejecutá `ollama serve`.
- **El modelo no existe**: descargalo con `ollama pull <modelo>`.
- **Respuesta vacía**: el modelo agotó `max_tokens` razonando. El chat de compañeros ya pide
  `think=False`; si usás el cliente directo con un modelo pensante, subí el máximo o
  desactivá el razonamiento.
