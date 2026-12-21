from datetime import datetime
from typing import Optional

from app.modules.audit.models import AuditoriaBase


class AuditoriaRead(AuditoriaBase):
    id: int
    usuario_id: Optional[int]
    companero_id: Optional[int]
    fecha: datetime
    model_config = {"from_attributes": True}