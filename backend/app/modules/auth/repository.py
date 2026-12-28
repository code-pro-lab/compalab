from sqlmodel import Session, select

from app.modules.auth.models import Usuario


def get_usuario_por_username(session: Session, username: str) -> Usuario | None:
    return session.exec(select(Usuario).where(Usuario.username == username)).first()


def crear_usuario(
    session: Session,
    username: str,
    email: str,
    password_hash: str,
    rol: str = "usuario",
) -> Usuario:
    usuario = Usuario(
        username=username, email=email, password_hash=password_hash, rol=rol
    )
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario
