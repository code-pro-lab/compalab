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
| `JWT_SECRET` | Clave de 32 caracteres o más para firmar los tokens JWT |
| `DATABASE_URL` | URL de SQLite (`sqlite:///./compalab.db` por defecto) |
| `SERVER_PORT` | Todavía sin uso: el puerto 8000 está fijo en los comandos |

## API

Todo vive bajo `/api` (el detalle interactivo está en `/api/docs`):

| Método y ruta | Qué hace |
|---|---|
| `GET /api/health` | Estado del server y del core de IA |
| `GET /api/modelos` | Modelos que expone el core de IA |
| `POST /api/auth/registro`, `POST /api/auth/login` | Registro de usuarios y login con token JWT |
| `GET/POST/PUT/PATCH /api/companeros/` | CRUD de compañeros (crear y editar, sólo admin) |
| `GET/POST/PATCH/DELETE /api/conversaciones/` | Conversaciones y mensajes del usuario autenticado |
| `POST /api/chat` | Conversa con un compañero y responde por streaming (SSE); pide token y ser dueño de la conversación |
| `GET /api/auditoria/` | Eventos de auditoría con filtros (sólo admin) |

```bash
# estado (503 con {"status":"ok","ia":"error"} si el core de IA no responde)
curl http://localhost:8000/api/health
# {"status":"ok","ia":"ok"}

# modelos disponibles (lista vacía es válida)
curl http://localhost:8000/api/modelos
# {"modelos":["qwen3.5:4b"]}

# login (el arranque siembra admin_rrhh / Admin1234! y ana, luis, carla / Usuario1234!)
curl -X POST "http://localhost:8000/api/auth/login?username=admin_rrhh&password=Admin1234!"

# chat por streaming: -N desactiva el buffer de curl
curl -N -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"conversation_id": 1, "message": "Hola, ¿quién sos?"}'
```

La respuesta del chat es `text/event-stream` con eventos `token` (cada fragmento), `done` al
terminar y `error` si la IA se corta a mitad de la respuesta. Antes de abrir el stream, los
errores vuelven como JSON: `400` mensaje vacío, `401` sin token, `403` conversación de otro
usuario, `404` conversación inexistente, `409` compañero inactivo y `502`/`503`/`504` si el core
de IA responde mal, no está o tarda demasiado.

Los usuarios, compañeros, conversaciones, mensajes y auditoría viven en SQLite (`compalab.db`)
y persisten al reiniciar. Al arrancar, `lifespan` crea las tablas y siembra los datos iniciales
(también se puede ejecutar `uv run python -m scripts.seed`). Los compañeros sembrados son
`1 → Lucía`, `2 → Tomás` y `3 → Nina` (inactiva, responde `409`); para chatear, creá una
conversación con `POST /api/conversaciones/?companero_id=1` usando el token del dueño. A la IA
se le mandan los últimos `MAX_CONTEXT_MESSAGES` mensajes de la conversación. El detalle está en
las decisiones [0002](docs/decisiones/0002-chat-streaming-datos-en-memoria.md) y
[0004](docs/decisiones/0004-sqlite-persistencia.md).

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
