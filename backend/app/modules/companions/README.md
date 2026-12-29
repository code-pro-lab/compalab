# companions

Compañeros virtuales: identidad, personalidad y configuración de IA. La tabla `companero` vive en
SQLite (`models.py`, `reglas` como lista de strings en una columna JSON); `data.py` siembra los
compañeros de ejemplo que usa `app/core/seed.py`.

Capas actuales: `models.py`, `schemas.py` (`Companion` para el prompt y `CompaneroRead`),
`repository.py` (CRUD), `service.py` (`get_companion(session, id)` para el chat), `router.py`
(CRUD en `/api/companeros/`: crear y editar sólo admin, listar y ver cualquier usuario
autenticado) y `prompt_builder.py` (arma el system prompt).
