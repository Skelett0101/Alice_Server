from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import uuid

class Paquete(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tipo: str  # "mensaje_usuario", "confirmacion", "ping", "pong", "respuesta", "alerta", "error"
    token: Optional[str] = None
    datos: Dict[str, Any] = {}
