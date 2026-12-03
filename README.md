# Compalab

API de compañeros virtuales para soporte técnico y gestiones de laboratorio.
Esta versión incluye un único compañero virtual de soporte técnico; la idea es
tener varios compañeros o poder dar de alta más compañeros más adelante.
Recibe mensajes de usuario en FastAPI, consulta un modelo local de Ollama y, cuando
corresponde, registra un ticket en SQLite.

## Inicio rápido

Requisitos: Python >= 3.12 y un servidor de Ollama con el modelo configurado.

1. Instalá las dependencias (declaradas en `pyproject.toml`):

   ```bash
   uv sync
   ```

2. Arrancá Ollama y verificá que el modelo esté disponible.

3. Levantá la API:

   ```bash
   uv run uvicorn app.main:app
   ```

   Uvicorn escucha en `http://127.0.0.1:8000` por defecto. La documentación
   interactiva de FastAPI queda en `/docs`.

4. Verificá que responde:

   ```bash
   curl http://127.0.0.1:8000/auditoria
   ```

## Endpoints

| Método | Ruta | Entrada | Salida |
|--------|------|---------|--------|
| POST | `/turno` | `SolicitudTurno` | `RespuestaTurno` |
| GET | `/auditoria` | — | `RespuestaAuditoria` |

### `POST /turno`

```json
{ "id_usuario": "usuario-1", "texto": "La PC del laboratorio no enciende" }
```

```json
{
  "respuesta": "¿Me indicás qué número de PC es?",
  "herramienta": null,
  "ticket_id": null
}
```

- Entrada inválida (campo faltante o vacío): `422`.
- Falla al comunicarse con el modelo o respuesta con formato inválido: `503`.

### `GET /auditoria`

Devuelve los registros de ticket del más reciente al más antiguo:

```json
{
  "total": 1,
  "registros": [
    { "id": 1, "ticket_id": "T-001", "id_usuario": "u1", "evento": "Ticket creado" }
  ]
}
```

## Cómo funciona un turno

1. `ServicioTurnos` pide una decisión al modelo con el texto y el historial del usuario.
2. Guarda el mensaje del usuario y la decisión del asistente en el historial.
3. Si el modelo pide la herramienta `crear_ticket`, crea el ticket en SQLite, limpia
   el historial de ese usuario y devuelve el `ticket_id` (formato `T-001`).
4. Si no hay herramienta, devuelve solo la respuesta del modelo.

## Configuración

Se lee de variables de entorno, con estos valores por defecto:

| Variable | Por defecto | Uso |
|----------|-------------|-----|
| `COMPALAB_URL_OLLAMA` | `http://localhost:11434/api/chat` | Endpoint de chat de Ollama |
| `COMPALAB_MODELO_OLLAMA` | `qwen2.5:3b` | Modelo usado |
| `COMPALAB_MAX_MENSAJES_HISTORIAL` | `6` | Mensajes recordados por usuario |
| `COMPALAB_RUTA_BASE_DATOS` | `auditoria.db` | Archivo SQLite de tickets |
| `COMPALAB_TIEMPO_ESPERA_OLLAMA` | `30` | Timeout de la llamada al modelo (segundos) |

## Estructura

| Archivo | Responsabilidad |
|---------|-----------------|
| `app/main.py` | Punto de entrada: arma configuración, dependencias y `app` |
| `app/aplicacion.py` | Aplicación FastAPI y definición de las rutas |
| `app/servicio.py` | Orquesta un turno: modelo, historial y tickets |
| `app/llm.py` | Cliente HTTP de Ollama y validación de la decisión |
| `app/prompts.py` | Prompt del compañero de soporte técnico |
| `app/historial.py` | Historial breve de conversación por usuario (en memoria) |
| `app/repositorio.py` | Tickets y auditoría sobre SQLite |
| `app/config.py` | Configuración desde variables de entorno |
| `app/esquemas.py` | Esquemas Pydantic de entrada y salida |

Para el detalle de componentes y flujos, ver [`docs/arquitectura.md`](docs/arquitectura.md).

## Pruebas

```bash
uv run pytest
```

`tests/test_turnos.py` cubre, con un modelo falso: acumulación del historial,
cierre de conversación al crear ticket, listado de auditoría, entrada inválida
(`422`) y error del modelo (`503`).

## Notas

- El historial vive en memoria: se pierde al reiniciar el proceso.
- La base de auditoría es un archivo SQLite local con una tabla `auditoria`.
- El modelo debe responder un JSON válido; si no, la API devuelve `503`.
