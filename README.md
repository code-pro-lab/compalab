# Compalab — Issue #33: Usuarios, compañeros, historial y auditoría

Backend para el sistema de compañeros virtuales de Compalab. Permite registrar usuarios, crear compañeros con personalidad propia, conversar con ellos y auditar todo lo que ocurre.

## Qué pide el issue

Objetivo: que el sistema tenga compañeros virtuales con personalidad propia, usuarios que conversan con ellos y registro de todo lo que pasa.

Tareas del issue:

1. Crear base SQLite con SQLModel y tablas: usuarios, compañeros, conversaciones, mensajes y auditoría.
2. Definir tabla compañeros con: identidad (nombre, cargo, edad, avatar), personalidad (carácter, tono, reglas, instrucciones extra), IA (modelo, temperatura, máximo de tokens) y gestión (responsable, activo/inactivo, fecha de creación).
3. Crear servicio `prompt_builder.py` que arme el system prompt a partir de los campos del compañero.
4. Endpoints de registro y login con JWT, contraseñas hasheadas.
5. Roles admin (RRHH de IA) y usuario, con dependencia que proteja endpoints.
6. CRUD de compañeros: crear, editar, activar/desactivar, listar, ver. Solo admin crea y edita; cualquier usuario lista activos.
7. CRUD de conversaciones: crear, listar las mías (filtrables por compañero), ver con mensajes, renombrar, borrar.
8. Guardar automáticamente cada mensaje del usuario y del compañero.
9. Registrar en auditoría quién hizo qué y con qué compañero: login, mensaje, creación/edición de compañero y errores.
10. `GET /api/auditoria` solo para admin, con filtros por usuario, compañero y fecha.
11. Script que genere un admin, dos o tres usuarios y dos compañeros de ejemplo con personalidades distintas.

Datos de prueba: este issue no depende de los demás. Se prueba todo desde Swagger y el script del paso 11 genera los datos.

## Criterios de aceptación

- [ ] Dos compañeros con distinta personalidad responden de forma claramente distinta
- [ ] Un usuario no puede ver las conversaciones de otro
- [ ] Solo el admin crea y edita compañeros y ve la auditoría
- [ ] Cada compañero tiene un responsable asignado
- [ ] Las contraseñas están hasheadas y los datos persisten al reiniciar

## Stack

- FastAPI
- SQLModel (SQLite)
- bcrypt + PyJWT (autenticación)
- Python 3.12

## Estructura

```
sprint_4/
├── README.md
└── backend/
    ├── requirements.txt
    ├── seed.py
    └── app/
        ├── __init__.py
        ├── main.py
        ├── database.py
        ├── models.py
        ├── auth.py
        ├── prompt_builder.py
        ├── crud.py
        └── routers/
            ├── __init__.py
            ├── auth.py
            ├── companeros.py
            ├── conversaciones.py
            └── auditoria.py
```

## Cómo levantar y probar

```powershell
cd C:\Users\kathe\OneDrive\Desktop\sprint_4\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Swagger: http://127.0.0.1:8000/docs

## Credenciales de prueba (generadas por seed.py)

| Usuario | Contraseña | Rol |
|---------|-----------|-----|
| admin_rrhh | Admin1234! | admin |
| ana | Usuario1234! | usuario |
| luis | Usuario1234! | usuario |
| carla | Usuario1234! | usuario |

Compañeros de ejemplo:

| ID | Nombre | Cargo | Personalidad | Responsable |
|----|--------|-------|--------------|-------------|
| 1 | Lucía | Recepcionista | amable, paciente | admin_rrhh |
| 2 | Martín | Asistente Técnico | serio, riguroso | admin_rrhh |

## Cómo verificar los criterios de aceptación

1. **Dos compañeros responden distinto** — abrí Swagger, logueate como admin, creá una conversación con Lucía (id=1) y otra con Martín (id=2). Enviá el mismo mensaje a ambas. Lucía responde cálida/amable; Martín responde técnico/serio.
2. **Usuario no ve conversaciones ajenas** — con token de `ana`, creá una conversación. Con token de `luis`, creá otra. Intentá ver la de Luis con el token de Ana → **403 Forbidden**.
3. **Solo admin crea/edita compañeros y ve auditoría** — con token de usuario común intentá `POST /companeros/` o `GET /auditoria/` → **403**. Con token de `admin_rrhh` funciona.
4. **Cada compañero tiene responsable** — al crear un compañero, `responsable_id` se asigna automáticamente al admin autenticado.
5. **Contraseñas hasheadas y persisten** — abrí `compalab.db` con un visor de SQLite y chequeá la columna `password_hash` (empieza con `$2b$`, bcrypt). La base es un archivo en disco, sobrevive a reinicios del servidor.

## Endpoints principales

- `POST /auth/registro` — registrar usuario
- `POST /auth/login` — login, devuelve JWT
- `GET /companeros/` — listar compañeros
- `POST /companeros/` — crear compañero (solo admin, responsable automático)
- `PUT /companeros/{id}` — editar compañero (solo admin)
- `PATCH /companeros/{id}/activar` o `/desactivar` (solo admin)
- `POST /conversaciones/` — crear conversación
- `GET /conversaciones/` — listar mis conversaciones
- `GET /conversaciones/{id}` — ver conversación con mensajes
- `POST /conversaciones/{id}/mensajes` — enviar mensaje
- `GET /auditoria/` — solo admin, filtros por usuario, compañero y fecha
- `GET /health` — estado del servicio
- `GET /v1/models` — lista de modelos (para clientes OpenAI-compatible)

## Notas

- La respuesta del compañero por mensaje es simulada (refleja la personalidad definida en `caracter` y `tono`). La integración con un modelo de IA real (por ejemplo, Nemotron 3 Ultra vía NVIDIA API) queda como paso posterior al issue #33.
- La base de datos es `compalab.db` en la carpeta `backend/`.
