# conversations

Conversaciones, mensajes y chat por streaming. Cada conversación pertenece a un usuario y a un
compañero; `models.py` define las tablas `conversacion` y `mensaje` (roles `"user"` y
`"assistant"`).

`repository.py` expone `ConversationRepository(session)` sobre la sesión de cada request,
manteniendo la interfaz del chat de #32 (`get_companion_id`, `get_messages`, `append_turn`), más
las funciones del #33 (crear, listar, ver, renombrar y borrar conversaciones y mensajes).
`service.py` valida el turno, el dueño y arma el stream (`start_chat`), y registra la auditoría
del mensaje al terminar.

Routers: `router.py` expone `POST /api/chat` con streaming SSE (pide token y verifica que el
usuario sea dueño o admin); `router_conversaciones.py` expone el CRUD en `/api/conversaciones/`.
