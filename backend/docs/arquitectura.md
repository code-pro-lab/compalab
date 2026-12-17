# Arquitectura del server

El server es un **monolito modular por dominio**: cada dominio vive en su carpeta dentro de
`backend/app/modules/` y adentro tiene sólo las capas que necesita. La composición (crear la
app y montar los routers) queda en `backend/app/main.py`; lo transversal, en
`backend/app/core/`.

## Capas por módulo

| Archivo | Responsabilidad | Regla |
|---|---|---|
| `router.py` | Endpoints HTTP, validación de entrada y salida | No habla con el core de IA ni con la base de datos directamente |
| `service.py` | Reglas del dominio, orquesta cliente y repositorio | No conoce `Request`/`Response` de FastAPI |
| `repository.py` | Persistencia | No conoce HTTP |
| `schemas.py` | Contratos Pydantic (entrada, salida, configuración) | Sin lógica |
| `models.py` | Tablas/modelos de base de datos | Sin lógica de negocio |
| `<cliente>.py` | Adaptador a un servicio externo (por ejemplo `ia_client.py`) | No conoce FastAPI |

No se crean archivos vacíos «por si acaso»: cada capa aparece cuando el issue la necesita.

## Regla de dependencias

La clave del desacople es que las dependencias van en un solo sentido:

```
# Rutas relativas a backend/app/
main.py ──> modules/*/router.py ──> modules/*/service.py ──> modules/*/repository.py
                                          │
                                          └──> modules/*/<cliente>.py ──> servicio externo
modules/* ──> core/ (sí)
core/ ──> modules/* (NO)
modules/a ──> modules/b (NO): si hace falta, se pasa por service o por un contrato común
```

## Nombre de los archivos

- `router.py`, no `routes.py`: es el nombre que ya usa el módulo `health` y el que sigue a
  `APIRouter` de FastAPI.
- Si un módulo crece, se divide **adentro** del módulo por recurso (por ejemplo
  `conversations/conversations/` y `conversations/messages/`), cada uno con sus capas.
  El disparador es tener dos o más recursos independientes o un archivo de rutas de
  ~250-300 líneas, no una cantidad fija de archivos.

## Mapa de dominios

| Módulo | Issue | Alcance |
|---|---|---|
| `health` | #32 | Estado del server y del core de IA |
| `ia` | #31, #32 | Cliente del core de IA, listado de modelos y streaming |
| `auth` | #33 | Usuarios, registro/login, token JWT y roles |
| `companions` | #33 | Compañeros y armado del system prompt |
| `conversations` | #32, #33 | Conversaciones, mensajes, turno y streaming |
| `audit` | #33 | Eventos de auditoría y su consulta |

## Tests

El árbol de `backend/tests/` espeja el de `backend/app/`: cada módulo trae sus tests al lado de
su carpeta. Nadie toca los tests de otro módulo.

## Nota sobre los issues

Algunos issues describen la estructura con capas en la raíz (`routes/`, `services/`,
`models/`, `config.py`). Esa redacción se interpreta como **capas internas de cada
dominio**: la configuración vive en `core/config.py` y las carpetas de nivel superior son
`backend/` y `frontend/`, cada una con su propia documentación.
