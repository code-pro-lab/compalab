"""Siembra inicial de usuarios y compañeros en SQLite."""

from sqlmodel import Session, select

from app.core.database import engine
from app.modules.audit.models import Auditoria
from app.modules.audit.service import registrar_auditoria
from app.modules.auth.models import Usuario
from app.modules.auth.service import hash_password
from app.modules.companions.data import COMPANIONS
from app.modules.companions.models import Companero


def sembrar_datos_iniciales(session: Session | None = None) -> None:
    """Crea el admin, los usuarios de prueba y los compañeros si faltan.

    Es idempotente: se puede llamar en cada arranque sin duplicar registros.
    """
    if session is None:
        with Session(engine) as propia:
            sembrar_datos_iniciales(propia)
        return

    admin = session.exec(
        select(Usuario).where(Usuario.username == "admin_rrhh")
    ).first()
    if admin is None:
        admin = Usuario(
            username="admin_rrhh",
            email="admin@compalab.local",
            password_hash=hash_password("Admin1234!"),
            rol="admin",
        )
        session.add(admin)
        session.commit()
        session.refresh(admin)

    for username in ("ana", "luis", "carla"):
        existe = session.exec(
            select(Usuario).where(Usuario.username == username)
        ).first()
        if existe is None:
            session.add(
                Usuario(
                    username=username,
                    email=f"{username}@compalab.local",
                    password_hash=hash_password("Usuario1234!"),
                    rol="usuario",
                )
            )
    session.commit()

    for companero_id, datos in COMPANIONS.items():
        if session.get(Companero, companero_id) is None:
            session.add(
                Companero(
                    id=companero_id,
                    nombre=datos.nombre,
                    cargo=datos.cargo,
                    edad=datos.edad,
                    caracter=datos.caracter,
                    tono=datos.tono,
                    reglas=list(datos.reglas),
                    instrucciones_extra=datos.instrucciones_extra,
                    modelo=datos.modelo,
                    temperatura=datos.temperatura,
                    max_tokens=datos.max_tokens,
                    activo=datos.activo,
                    responsable_id=admin.id,
                )
            )
    session.commit()

    if session.exec(select(Auditoria)).first() is None:
        registrar_auditoria(
            session=session,
            accion="seed",
            detalle="Datos iniciales generados por app/core/seed.py",
            usuario_id=admin.id,
        )
