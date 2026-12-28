from datetime import datetime

from app.modules.audit.models import AuditoriaBase


class AuditoriaRead(AuditoriaBase):
    id: int
    usuario_id: int | None
    companero_id: int | None
    fecha: datetime
    model_config = {"from_attributes": True}
