from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from pipefy_clientes_api.database import Base, engine, get_db
from pipefy_clientes_api.models import Cliente, PipefyEvent
from pipefy_clientes_api.schemas import (
    ClienteCreate,
    ClienteResponse,
    PipefyEventPayload,
    PipefyEventResponse,
)
from pipefy_clientes_api.services.pipefy_client import PipefyClient

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Clientes Pipefy")


@app.post("/clientes", response_model=ClienteResponse, status_code=201)
def criar_cliente(payload: ClienteCreate, db: Session = Depends(get_db)):
    cliente = Cliente(
        cliente_nome=payload.cliente_nome,
        cliente_email=payload.cliente_email,
        tipo_solicitacao=payload.tipo_solicitacao,
        valor_patrimonio=payload.valor_patrimonio,
        status="Aguardando Análise",
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pipefy_client = PipefyClient()

    pipefy_payload = pipefy_client.build_create_card_payload(
        cliente_nome=cliente.cliente_nome,
        cliente_email=cliente.cliente_email,
        tipo_solicitacao=cliente.tipo_solicitacao,
        valor_patrimonio=cliente.valor_patrimonio,
    )

    return {
        "id": cliente.id,
        "cliente_nome": cliente.cliente_nome,
        "cliente_email": cliente.cliente_email,
        "tipo_solicitacao": cliente.tipo_solicitacao,
        "valor_patrimonio": cliente.valor_patrimonio,
        "status": cliente.status,
        "pipefy_payload": pipefy_client.simulate_create_card(pipefy_payload),
        #"pipefy_payload": pipefy_client.send_to_pipefy(pipefy_payload),
    }
    
@app.post("/webhooks/pipefy/card-updated", response_model=PipefyEventResponse)
def pipefy_card_updated(
    payload: PipefyEventPayload,
    db: Session = Depends(get_db),
):
    evento_existente = (
        db.query(PipefyEvent)
        .filter(PipefyEvent.event_id == payload.event_id)
        .first()
    )

    if evento_existente:
        return {
            "processed": False,
            "duplicated": True,
            "cliente_email": payload.cliente_email,
            "status": None,
            "prioridade": None,
            "pipefy_payload": None,
        }

    cliente = (
        db.query(Cliente)
        .filter(Cliente.cliente_email == payload.cliente_email)
        .first()
    )

    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    prioridade = (
        "prioridade_alta"
        if cliente.valor_patrimonio >= 200000
        else "prioridade_normal"
    )

    cliente.status = "Processado"
    cliente.prioridade = prioridade

    evento = PipefyEvent(
        event_id=payload.event_id,
        card_id=payload.card_id,
        cliente_email=payload.cliente_email,
    )

    db.add(evento)
    db.commit()
    db.refresh(cliente)

    pipefy_client = PipefyClient()

    pipefy_payload = pipefy_client.build_update_card_fields_payload(
        card_id=payload.card_id,
        status="Processado",
        prioridade=prioridade,
    )

    return {
        "processed": True,
        "duplicated": False,
        "cliente_email": cliente.cliente_email,
        "status": cliente.status,
        "prioridade": cliente.prioridade,
        "pipefy_payload": pipefy_client.simulate_update_card_fields(pipefy_payload),
        #"pipefy_payload": pipefy_client.send_to_pipefy(pipefy_payload),
    }