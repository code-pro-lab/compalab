# conversations

Conversaciones y mensajes: cada conversación pertenece hoy a un compañero sembrado; el usuario
dueño todavía no existe. `repository.py` guarda el historial en memoria (se pierde al reiniciar),
`service.py` valida el turno y arma el stream (`start_chat`), y `router.py` expone `POST /api/chat`
con streaming SSE.

Capas actuales: `repository.py`, `router.py`, `schemas.py` y `service.py`. No hay `models.py` ni base
de datos: la persistencia, el historial por usuario y la auditoría siguen previstos para el issue
#33.
