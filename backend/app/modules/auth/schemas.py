from datetime import datetime

from app.modules.auth.models import UsuarioBase


class UsuarioRead(UsuarioBase):
    id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}
