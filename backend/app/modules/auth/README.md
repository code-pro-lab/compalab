# auth

Usuarios, registro/login con token JWT y roles (`admin` y `usuario`). Lo implementa el issue #33.

Capas actuales: `models.py` (tabla `usuario`), `schemas.py` (`UsuarioRead`), `repository.py`,
`service.py` (`bcrypt`, JWT firmado con `JWT_SECRET`) y `router.py` (`POST /api/auth/registro` y
`POST /api/auth/login`). El registro público siempre crea usuarios con `rol="usuario"`; los
admins se siembran directo en la base (`core/seed.py`). `dependencies.py` expone
`obtener_usuario_actual` y `usuario_actual_admin` para que el resto de los módulos proteja sus
endpoints.
