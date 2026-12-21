from typing import List, Optional

from sqlmodel import Session, select

from app.modules.companions.models import Companero


def crear_companero(session: Session, datos, responsable_id: Optional[int] = None) -> Companero:
    data = datos.model_dump()
    if responsable_id is not None:
        data["responsable_id"] = responsable_id
    companero = Companero(**data)
    session.add(companero)
    session.commit()
    session.refresh(companero)
    return companero


def listar_companeros(session: Session, solo_activos: bool = False) -> List[Companero]:
    stmt = select(Companero)
    if solo_activos:
        stmt = stmt.where(Companero.activo == True)
    return session.exec(stmt).all()


def obtener_companero(session: Session, companero_id: int) -> Optional[Companero]:
    return session.get(Companero, companero_id)


def editar_companero(session: Session, companero_id: int, datos) -> Optional[Companero]:
    companero = session.get(Companero, companero_id)
    if not companero:
        return None
    data = datos.model_dump(exclude_unset=True)
    for clave, valor in data.items():
        setattr(companero, clave, valor)
    session.add(companero)
    session.commit()
    session.refresh(companero)
    return companero


def activar_desactivar_companero(session: Session, companero_id: int, activo: bool) -> Optional[Companero]:
    companero = session.get(Companero, companero_id)
    if not companero:
        return None
    companero.activo = activo
    session.add(companero)
    session.commit()
    session.refresh(companero)
    return companero
