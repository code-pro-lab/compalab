"""Tests de las tablas del #33 repartidas en los módulos."""

from sqlalchemy import inspect
from sqlmodel import SQLModel, create_engine

from app.modules.audit.models import Auditoria
from app.modules.auth.models import Usuario
from app.modules.companions.models import Companero
from app.modules.conversations.models import Conversacion, Mensaje


def test_se_crean_las_cinco_tablas() -> None:
    """Con los modelos de todos los módulos cargados, se crean sus tablas."""
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)

    tablas = inspect(engine).get_table_names()
    for modelo in (Usuario, Companero, Conversacion, Mensaje, Auditoria):
        assert modelo.__tablename__ in tablas
