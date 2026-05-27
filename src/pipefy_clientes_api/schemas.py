from pydantic import BaseModel, EmailStr, Field, ConfigDict


class ClienteCreate(BaseModel):
    cliente_nome: str = Field(..., min_length=2)
    cliente_email: EmailStr
    tipo_solicitacao: str = Field(..., min_length=2)
    valor_patrimonio: int = Field(..., ge=0)


class ClienteResponse(ClienteCreate):
    id: int
    status: str
    pipefy_payload: dict

    class Config:
        model_config = ConfigDict(from_attributes=True)
        
class PipefyEventPayload(BaseModel):
    event_id: str = Field(..., min_length=1)
    card_id: str = Field(..., min_length=1)
    cliente_email: EmailStr
    timestamp: str


class PipefyEventResponse(BaseModel):
    processed: bool
    duplicated: bool
    cliente_email: str
    status: str | None = None
    prioridade: str | None = None
    pipefy_payload: dict | None = None