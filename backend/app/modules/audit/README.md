# audit

Registro de actividad: quién hizo qué, con qué compañero y cuándo (login, mensajes, altas y
ediciones, borrados, seed y errores del chat con `accion="error_chat"`). La consulta es sólo para
admin y admite filtros. Lo implementa el issue #33.

Capas actuales: `models.py` (tabla `auditoria`), `schemas.py` (`AuditoriaRead`),
`repository.py` (`registrar_auditoria` y `listar_auditoria`), `service.py` (fachada del módulo
según decisión 0003) y `router.py` (`GET /api/auditoria`, filtros por `usuario_id`,
`companero_id`, `fecha_desde` y `fecha_hasta`).
