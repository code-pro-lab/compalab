# Compalab

Compañeros virtuales con IA local: el server FastAPI habla con un core de IA que corre en la
misma máquina (Ollama), y la interfaz web consume el server.

## Estructura del repositorio

```
compalab/
├── server/     # backend FastAPI (módulos por dominio)
├── frontend/   # interfaz web (estructura inicial)
└── docs/       # notas y decisiones de diseño
```

La convención de módulos, capas y dependencias del server está en
[docs/arquitectura.md](docs/arquitectura.md).

## Requisitos

- [uv](https://docs.astral.sh/uv/) (maneja Python y las dependencias)
- [Ollama](https://ollama.com/) para el core de IA local
- Git

Python no hace falta instalarlo a mano: `uv` lo resuelve (se necesita 3.12 o superior).

## Instalación

```bash
git clone git@github.com:code-pro-lab/compalab.git
cd compalab/server
uv sync
```

`uv sync` crea el entorno virtual e instala todas las dependencias.

## Levantar el core de IA

1. Iniciá Ollama (si no corre como servicio):

   ```bash
   ollama serve
   ```

2. Descargá el modelo que vas a usar:

   ```bash
   ollama pull qwen3.5:4b
   ```

3. Verificá que responda en `localhost`:

   ```bash
   curl http://localhost:11434/api/tags
   ```

Ollama escucha sólo en `localhost:11434`: el único que se comunica con él es el server.

## Configuración

```bash
cd server
cp .env.example .env
```

Variables principales (ver `.env.example`):

| Variable | Uso |
|---|---|
| `IA_BASE_URL` | URL del core de IA (`http://localhost:11434`) |
| `SERVER_PORT` | Puerto del server (`8000`) |
| `JWT_SECRET` | Clave para firmar sesiones (se usa en el módulo de usuarios) |
| `IA_DEFAULT_MODEL` | Modelo por defecto de los compañeros |
| `MAX_CONTEXT_MESSAGES` | Mensajes de contexto que se conservan |
| `IA_FAKE_RESPONSES` | Respuestas fijas mientras la IA no está lista |

El `.env` es local de cada máquina y no se versiona.

## Levantar el server

```bash
cd server
uv run uvicorn app.main:app --reload --port 8000
```

Verificación rápida:

```bash
curl http://localhost:8000/api/health
# {"status":"ok","ia":"ok"}
```

Si el core de IA no responde, `health` contesta `503` con `{"status":"ok","ia":"error"}`.

La documentación interactiva de la API queda en `http://localhost:8000/docs`.

## Endpoints de la API

Todo lo que no es front vive bajo `/api` (el detalle interactivo está en `/docs`):

| Método y ruta | Qué hace |
|---|---|
| `GET /api/health` | Estado del server y del core de IA |
| `GET /api/modelos` | Modelos que expone el core de IA |
| `POST /api/chat` | Conversa con un compañero y responde por streaming (SSE) |

```bash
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

### Datos en memoria

Hasta #33 no hay base de datos: los compañeros de ejemplo y el historial viven en memoria y
se pierden al reiniciar el server. Conversaciones sembradas: `1 → Lucía`, `2 → Tomás` y
`3 → Nina` (inactiva, responde `409`). A la IA se le mandan los últimos
`MAX_CONTEXT_MESSAGES` mensajes de la conversación.

### Front

`/` sirve `frontend/index.html`, un placeholder hasta que se defina la tecnología del front.
El mount de estáticos va al final, así que `/api` y `/docs` siguen funcionando.

## Probar la IA desde la terminal

```bash
cd server
uv run python -m scripts.check_ia "Hola, ¿quién sos?"
```

El script usa la configuración del `.env` y muestra la respuesta del modelo.

## Tests y lint

```bash
cd server
uv run pytest
uv run ruff check .
```

Los tests del cliente de IA no necesitan Ollama corriendo: usan un transporte simulado.

## Evitar las cachés de Python en el árbol

`__pycache__`, `.pytest_cache` y `.ruff_cache` se crean solas al correr tests o el server y
ensucian el explorador del IDE. Git ya las ignora, pero para que ni siquiera se escriban
adentro del repo alcanza con redirigir la caché de bytecode:

```bash
export PYTHONPYCACHEPREFIX="$HOME/.cache/compalab-pycache"
```

Va en el shell (o en el script que levanta el server), no en `server/.env`: ese archivo lo
lee la aplicación con pydantic, no el intérprete de Python.

## Problemas comunes

- **`uv: command not found`**: instalá uv y asegurate de que `~/.local/bin` esté en el
  `PATH`.
- **`Connection refused` contra `localhost:11434`**: Ollama no está corriendo; ejecutá
  `ollama serve`.
- **El modelo no existe**: descargalo con `ollama pull <modelo>` y revisá que el nombre
  coincida con `IA_DEFAULT_MODEL`.
- **Respuesta vacía o `El core de IA no devolvió contenido`**: el modelo razona antes de
  responder y agotó `max_tokens`. El chat de compañeros ya pide `think=False`; si usás el
  cliente directo con un modelo pensante, subí el máximo o desactivá el razonamiento.
- **Timeout**: los modelos locales pueden tardar; el cliente espera hasta 120 s.
- **No lee el `.env`**: ejecutá los comandos desde `server/`, que es donde se busca.
