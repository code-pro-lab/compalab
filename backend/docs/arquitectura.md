# Arquitectura del server

El server es un **monolito modular por dominio**: cada dominio vive en su carpeta dentro de
`backend/app/modules/` y adentro tiene sólo las capas que necesita. La composición (crear la
app y montar los routers) queda en `backend/app/main.py`; lo transversal, en
`backend/app/core/`.

## Capas por módulo

| Archivo | Responsabilidad | Regla |
|---|---|---|
| `router.py` | Endpoints HTTP, validación de entrada y salida, mapeo de errores a status | Recibe el cliente de IA y el repositorio por `Depends` y los pasa al `service`; no implementa reglas de dominio, no consulta la persistencia ni arma el payload de la IA |
| `dependencies.py` | Dependencias de FastAPI del módulo (por ejemplo `get_ia_client`) | Sin lógica de dominio ni endpoints |
| `service.py` | Reglas del dominio, orquesta cliente y repositorio | No conoce `Request`/`Response` de FastAPI |
| `repository.py` | Persistencia | No conoce HTTP |
| `schemas.py` | Contratos Pydantic (entrada, salida, configuración) | Sin lógica |
| `models.py` | Tablas/modelos de base de datos | Sin lógica de negocio |
| `<cliente>.py` | Adaptador a un servicio externo (por ejemplo `ia_client.py`) | No conoce FastAPI |

No se crean archivos vacíos «por si acaso»: cada capa aparece cuando el issue la necesita.
Las dependencias pueden vivir en un `dependencies.py` (`ia/dependencies.py`) o en el propio
`router.py` (`get_conversation_repository` en `conversations/router.py`).

## Regla de dependencias

La clave del desacople es que las dependencias van en un solo sentido:

```
# Rutas relativas a backend/app/
main.py ──> modules/*/router.py ──> modules/*/service.py ──> modules/*/repository.py
                    │                          │
                    │                          └──> modules/*/<cliente>.py ──> servicio externo
                    └── Depends: repositorio y cliente de IA

modules/* ──> core/ (sí)
core/ ──> modules/* (NO)
modules/a ──> modules/b (sólo por service o contrato público: ver decisiones/0003)
```

Excepción registrada en [decisiones/0004](decisiones/0004-sqlite-persistencia.md): los `models.py`
sí importan modelos de otros módulos cuando las tablas se relacionan por foreign keys.

`main.py` monta los routers bajo `/api` y usa `lifespan` para crear las tablas y sembrar los datos
iniciales. Los routers obtienen sus dependencias con `Depends` (`get_ia_client` desde
`ia/dependencies.py`, `get_session` desde `core/database.py`, `get_conversation_repository` desde
`conversations/router.py`, `obtener_usuario_actual` desde `auth/dependencies.py`) y traducen los
errores del `service` y del cliente de IA a un status HTTP (`HTTPException`, `503` sobre la
`Response` en `health`).

## Nombre de los archivos

- `router.py`, no `routes.py`: es el nombre que ya usa el módulo `health` y el que sigue a
  `APIRouter` de FastAPI.
- Si un módulo crece, se divide **adentro** del módulo por recurso (por ejemplo
  `conversations/conversations/` y `conversations/messages/`), cada uno con sus capas.
  El disparador es tener dos o más recursos independientes o un archivo de rutas de
  ~250-300 líneas, no una cantidad fija de archivos.

## Mapa de dominios

| Módulo | Issue | Estado | Alcance |
|---|---|---|---|
| `health` | #32 | Con código | Estado del server y del core de IA; el router recibe el `IaClient` por `Depends` |
| `ia` | #31, #32 | Con código | Cliente del core de IA, `dependencies.py` (cliente por request), listado de modelos y streaming |
| `companions` | #32, #33 | Con código | Compañeros en SQLite (CRUD en `/api/companeros/`) y armado del system prompt (`data.py` siembra, `prompt_builder.py`) |
| `conversations` | #32, #33 | Con código | Chat con streaming SSE y CRUD de conversaciones en SQLite; `/api/chat` pide token y dueño (ver decisiones/0002 y 0004) |
| `auth` | #33 | Con código | Usuarios, registro/login con JWT y roles; `dependencies.py` protege los endpoints |
| `audit` | #33 | Con código | Registro de eventos y consulta con filtros (`GET /api/auditoria`, sólo admin) |

Los módulos previstos pueden existir sólo como README con su alcance, sin código; los de la tabla
ya están implementados.

## Tests

El árbol de `backend/tests/` espeja el de `backend/app/` (`tests/core/` y
`tests/modules/<dominio>/`), más `conftest.py` y `test_main.py` en la raíz. Cada módulo trae sus
tests al lado de su carpeta. Nadie toca los tests de otro módulo. `conftest.py` da a cada test una
base SQLite en memoria vacía (`base_de_prueba`) y una clave JWT fija, sin tocar `compalab.db`.

## Nota sobre los issues

Algunos issues describen la estructura con capas en la raíz (`routes/`, `services/`,
`models/`, `config.py`). Esa redacción se interpreta como **capas internas de cada
dominio**: la configuración vive en `core/config.py` y las carpetas de nivel superior son
`backend/` y `frontend/`, cada una con su propia documentación.
