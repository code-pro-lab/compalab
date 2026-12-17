# 0003 · Imports entre módulos: sólo por service o contrato público

- **Fecha:** 2026-12-17
- **Issue:** #32 «Server FastAPI y chat con streaming»

## Contexto

`backend/docs/arquitectura.md` dice que `modules/a` no depende de `modules/b` y que, si hace falta,
«se pasa por service o por un contrato común». El chat necesita del compañero (datos y
armado del prompt) y del cliente de IA, que viven en otros módulos.

## Decisión

Un módulo puede importar de otro sólo su capa `service` o un adaptador/contrato público
(`ia_client.py`, `prompt_builder.py`), nunca su `router`:

- `health/service.py` → `ia/ia_client.py`.
- `conversations/service.py` → `companions` (compañero y prompt) e `ia` (cliente).
- `conversations/repository.py` guarda sólo tipos propios (`ChatMessage`), no tipos de `ia`.

Los routers no se importan entre sí: la composición de routers queda en `main.py`.

## Motivo

- Evita ciclos y acoplamiento entre endpoints.
- El `service` es la fachada de cada dominio: si cambia su implementación interna, el
  consumidor no se entera.
- `main.py` ya es el único lugar que conoce a todos los routers.

## Alternativas consideradas

- **Importar piezas sueltas de otro módulo** (por ejemplo `companions/data.py`): más corto,
  pero ata al consumidor a la implementación interna.
- **Mover compañeros e IA a un módulo común**: duplicaría dominios que ya tienen su alcance.

## Consecuencias

- Regla revisable en review: un import cruzado que no sea service o adaptador público es un
  hallazgo.
- Si aparece un contrato compartido real, se crea en `core/` o en un módulo dueño; no se
  importa una pieza suelta.
