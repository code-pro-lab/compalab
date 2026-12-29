# 0004 · Persistencia en SQLite e integración del #33

- **Fecha:** 2026-12-22
- **Issue:** #54 «Integrar usuarios, auth y auditoria del #33 a la estructura de modulos» (integra #33)

## Contexto

La decisión 0002 dejó compañeros y conversaciones en memoria para poder trabajar el chat y el
front sin esperar el modelo de datos del #33. El #33 trae SQLite, usuarios, JWT, roles y
auditoría, pero su rama había partido de un backend viejo (`app/routers`, `models.py`,
`crud.py`). El #54 mueve ese trabajo a los módulos actuales sin cambiar el streaming SSE de #32.

## Decisión

- **Base de datos:** SQLModel sobre SQLite. La URL sale de `DATABASE_URL` (`core/config.py`);
  `engine`, `create_db_and_tables()` y `get_session()` viven en `core/database.py`. Se agregaron
  `sqlmodel`, `bcrypt` y `pyjwt[crypto]` a `pyproject.toml` con `uv`.
- **Arranque:** `main.py` usa `lifespan` para crear las tablas y llamar a `sembrar_datos_iniciales()`
  (`core/seed.py`, idempotente). El mismo seed se puede ejecutar a mano con
  `uv run python -m scripts.seed`. Antes el server usaba `@router.on_event("startup")`, deprecado
  en FastAPI.
- **Tablas repartidas por módulo:** `Usuario` en `auth/models.py`, `Companero` en
  `companions/models.py`, `Conversacion` y `Mensaje` en `conversations/models.py`, `Auditoria` en
  `audit/models.py`. Cada `...Read` queda en el `schemas.py` de su módulo. Las fechas usan
  `datetime.now(timezone.utc)`: desde SQLModel 0.0.45 las fechas sin zona horaria se rechazan.
- **Repositorios sobre SQLite:** `companions/data.py` pasa a ser la semilla de compañeros y
  `companions/service.get_companion(session, id)` los lee de la base.
  `conversations/repository.py` reemplaza el `dict[int, list[ChatMessage]]` por un
  `ConversationRepository(session)` que mantiene la misma interfaz (`get_companion_id`,
  `get_messages`, `append_turn`), ahora sobre las tablas `Conversacion` y `Mensaje`. El flujo del
  chat de la decisión 0002 (prefetch del primer token, SSE `token`/`done`/`error`, guardar el turno
  recién al terminar bien) queda intacto.
- **Decisiones del paso 4b:**
  1. El endpoint de mensajes simulados del #33 (`POST /conversaciones/{id}/mensajes`) queda afuera:
     `/api/chat` ya responde con la IA real por streaming.
  2. `reglas` pasa a ser una **lista de strings** en una columna JSON de `Companero`, igual que el
     contrato `Companion` que usa `build_system_prompt`.
  3. Los roles en `Mensaje` se guardan como `"user"` y `"assistant"` (los que espera la IA), sin
     traducción.
  4. `/api/chat` exige `obtener_usuario_actual` y verifica que el usuario sea dueño de la
     conversación o admin (`401` sin token, `403` si es de otro). Al terminar un turno se guarda
     también un evento de auditoría `mensaje`; los intentos fallidos (validación, acceso denegado,
     errores del core de IA y cortes del stream) dejan un evento `error_chat` con IDs y motivo,
     sin contraseñas ni contenido del mensaje.
- **Auth y auditoría:** `auth` expone registro/login con `bcrypt` y JWT firmado con `JWT_SECRET`,
  y sus dependencias (`obtener_usuario_actual`, `usuario_actual_admin`) protegen los módulos. El
  registro público siempre crea usuarios con `rol="usuario"` (no acepta `rol`); el admin se crea
  directo en la base con `core/seed.py`.
  `audit` expone `GET /api/auditoria` con filtros por usuario, compañero y fecha, sólo para admin.
- **Excepción sobre imports en `models.py`:** la regla de la decisión 0003 (`modules/a` sólo
  importa `service` o contrato público de `modules/b`) tiene una excepción en los `models.py`:
  `auth/models.py` referencia a `Conversacion` y `Auditoria` en sus `Relationship`, y
  `companions/models.py`, `conversations/models.py` y `audit/models.py` importan `Usuario` (y
  `Conversacion` importa `Companero`) porque las tablas se relacionan por foreign keys. Son
  imports de modelos para SQLModel, no de routers ni de repositorios.

## Motivo

- Cumplir el #33 dentro de la arquitectura modular de `main` (#53) sin reescribir el chat ni el
  front: los cambios en el flujo de streaming son mínimos y el historial ahora persiste al
  reiniciar.
- Registrar la excepción de los `models.py` para que quede clara en review y no se confunda con un
  acoplamiento entre capas de negocio.

## Alternativas consideradas

- **Mantener los datos en memoria y sincronizar con SQLite**: duplicaría el estado y haría más
  difícil razonar sobre la persistencia y los tests.
- **`reglas` como texto y partirlo por renglones**: se descartó para que la tabla y el contrato
  `Companion.reglas` tengan el mismo tipo y no haya que convertir en cada lectura.
- **Guardar `"usuario"`/`"companero"` y traducir al leer**: se descartó para no tener dos
  vocabularios de roles entre la base y el core de IA.

## Consecuencias

- Para levantar el server hace falta `JWT_SECRET` de 32 caracteres o más en `backend/.env`.
- Los tests usan una base SQLite en memoria vacía por test y no tocan `compalab.db`.
- Quedan pendientes registrados en el PR: algunas validaciones siguen en los routers y
  `ruff check` marca avisos de estilo del código portado.
