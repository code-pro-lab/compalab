import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, create_db_and_tables, get_session
from app.models import Usuario, Companero
from app.auth import hash_password
from app.crud import (
    crear_usuario,
    crear_companero,
    registrar_auditoria,
)
from pydantic import BaseModel


class DatosCompanero(BaseModel):
    nombre: str
    cargo: str
    edad: int
    avatar: str = None
    caracter: str
    tono: str
    reglas: str
    instrucciones_extra: str = None
    modelo: str
    temperatura: float = 0.7
    max_tokens: int = 4096
    activo: bool = True


def main():
    create_db_and_tables()
    session = next(get_session())

    admin = crear_usuario(
        session=session,
        username="admin_rrhh",
        email="admin@compalab.local",
        password_hash=hash_password("Admin1234!"),
        rol="admin",
    )
    print(f"Admin creado: {admin.username} (id={admin.id})")

    for nombre in ["ana", "luis", "carla"]:
        crear_usuario(
            session=session,
            username=nombre,
            email=f"{nombre}@compalab.local",
            password_hash=hash_password("Usuario1234!"),
            rol="usuario",
        )
        print(f"Usuario creado: {nombre}")

    lucia = DatosCompanero(
        nombre="Lucía", cargo="Recepcionista", edad=28,
        caracter="amable, paciente, cálido", tono="cálido y profesional",
        reglas="Saludar siempre. No dar información médica. No prometer plazos.",
        instrucciones_extra="Si el usuario pide código, derivar al asistente técnico.",
        modelo="nvidia/nemotron-3-ultra-550b-a55b", temperatura=0.9, max_tokens=2048,
    )
    crear_companero(session, lucia, responsable_id=admin.id)
    print("Compañero creado: Lucía (recepcionista amable)")

    martin = DatosCompanero(
        nombre="Martín", cargo="Asistente Técnico", edad=35,
        caracter="serio, riguroso, directo", tono="técnico y preciso",
        reglas="Responder con datos verificables. No inventar. No usar emojis.",
        instrucciones_extra="Si la consulta es de salud, decir que no eres médico.",
        modelo="qwen3-4b-thinking", temperatura=0.3, max_tokens=4096,
    )
    crear_companero(session, martin, responsable_id=admin.id)
    print("Compañero creado: Martín (asistente técnico serio)")

    registrar_auditoria(
        session=session,
        accion="seed",
        detalle="Datos de prueba generados por seed.py",
        usuario_id=admin.id,
    )

    print("\nCredenciales:")
    print("  admin_rrhh / Admin1234!  (rol: admin)")
    print("  ana / Usuario1234!")
    print("  luis / Usuario1234!")
    print("  carla / Usuario1234!")


if __name__ == "__main__":
    main()
