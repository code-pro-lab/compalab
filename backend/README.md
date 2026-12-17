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

## Probar la IA

Desde la raíz:

```bash
uv --directory backend run python -m scripts.check_ia "Hola, ¿quién sos?"
```

- **No conecta con `localhost:11434`**: Ollama no está corriendo, ejecutá `ollama serve`.
- **El modelo no existe**: descargalo con `ollama pull <modelo>`.
- **Respuesta vacía**: el modelo agotó `max_tokens` razonando. Subilo o usá `think=False`.
