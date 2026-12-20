# companions

Compañeros virtuales: identidad, personalidad y configuración de IA. Por ahora es sólo lectura:
`schemas.py` define el contrato `Companion`, `data.py` siembra tres compañeros en memoria y
`service.py` expone `get_companion(id)`. `prompt_builder.py` arma el system prompt a partir de los
campos del compañero.

Capas actuales: `data.py`, `prompt_builder.py`, `schemas.py` y `service.py`. No hay `router.py`,
`repository.py`, `models.py` ni persistencia: el CRUD admin y la base de datos siguen previstos
para el issue #33.
