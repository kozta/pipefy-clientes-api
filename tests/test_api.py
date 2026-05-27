import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from pipefy_clientes_api.database import Base, get_db
from pipefy_clientes_api.main import app


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()

    test_database_url = f"sqlite:///{db_path}"

    engine = create_engine(
        test_database_url,
        connect_args={"check_same_thread": False},
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    os.close(db_fd)
    os.unlink(db_path)


def test_criar_cliente_payload_valido_salva_no_banco(client):
    response = client.post(
        "/clientes",
        json={
            "cliente_nome": "João Silva",
            "cliente_email": "joao.silva@example.com",
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 250000,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["cliente_nome"] == "João Silva"
    assert data["cliente_email"] == "joao.silva@example.com"
    assert data["status"] == "Aguardando Análise"


def test_webhook_define_prioridade_alta_quando_patrimonio_maior_ou_igual_200k(client):
    cliente_response = client.post(
        "/clientes",
        json={
            "cliente_nome": "João Silva",
            "cliente_email": "joao.silva@example.com",
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 250000,
        },
    )

    assert cliente_response.status_code == 201

    webhook_response = client.post(
        "/webhooks/pipefy/card-updated",
        json={
            "event_id": "evt_123",
            "card_id": "card_456",
            "cliente_email": "joao.silva@example.com",
            "timestamp": "2026-05-18T12:00:00Z",
        },
    )

    assert webhook_response.status_code == 200

    data = webhook_response.json()

    assert data["processed"] is True
    assert data["duplicated"] is False
    assert data["status"] == "Processado"
    assert data["prioridade"] == "prioridade_alta"


def test_webhook_bloqueia_event_id_duplicado(client):
    client.post(
        "/clientes",
        json={
            "cliente_nome": "Antonio Prado",
            "cliente_email": "antonio.prado@example.com",
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 100000,
        },
    )

    payload = {
        "event_id": "evt_duplicado_001",
        "card_id": "card_789",
        "cliente_email": "antonio.prado@example.com",
        "timestamp": "2026-05-18T12:00:00Z",
    }

    primeira_resposta = client.post(
        "/webhooks/pipefy/card-updated",
        json=payload,
    )

    segunda_resposta = client.post(
        "/webhooks/pipefy/card-updated",
        json=payload,
    )

    assert primeira_resposta.status_code == 200
    assert segunda_resposta.status_code == 200

    data = segunda_resposta.json()

    assert data["processed"] is False
    assert data["duplicated"] is True