# auth

Usuarios, registro/login, token JWT y roles (admin y usuario). Lo implementa el issue #33.

Capas previstas: `router.py`, `service.py`, `repository.py`, `schemas.py` y `models.py`
(tabla de usuarios). La dependencia que protege los endpoints vive acá y la usa el resto de
los módulos.
