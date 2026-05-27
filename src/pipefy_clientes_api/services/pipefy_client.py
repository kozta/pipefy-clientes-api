import os

import requests
from dotenv import load_dotenv

load_dotenv()


PIPEFY_CREATE_CARD_MUTATION = """
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
  }
}
"""

PIPEFY_UPDATE_FIELDS_VALUES_MUTATION = """
mutation UpdateFieldsValues($input: UpdateFieldsValuesInput!) {
  updateFieldsValues(input: $input) {
    success
    userErrors {
      field
      message
    }
    updatedNode {
      ... on Card {
        id
        fields {
          name
          value
        }
      }
    }
  }
}
"""


class PipefyClient:
    def __init__(self):
        self.api_url = os.getenv("PIPEFY_API_URL", "https://api.pipefy.com/graphql")
        self.token = os.getenv("PIPEFY_TOKEN")
        self.pipe_id = os.getenv("PIPEFY_PIPE_ID")

    def build_create_card_payload(
        self,
        *,
        cliente_nome: str,
        cliente_email: str,
        tipo_solicitacao: str,
        valor_patrimonio: int,
    ) -> dict:
        return {
            "query": PIPEFY_CREATE_CARD_MUTATION,
            "variables": {
                "input": {
                    "pipe_id": self.pipe_id,
                    "title": cliente_nome,
                    "fields_attributes": [
                        {
                            "field_id": "cliente_nome",
                            "field_value": cliente_nome,
                        },
                        {
                            "field_id": "cliente_email",
                            "field_value": cliente_email,
                        },
                        {
                            "field_id": "tipo_solicita_o",
                            "field_value": tipo_solicitacao,
                        },
                        {
                            "field_id": "valor_patrim_nio",
                            "field_value": str(valor_patrimonio),
                        },
                    ],
                }
            },
        }

    def build_update_card_fields_payload(
        self,
        *,
        card_id: str,
        status: str,
        prioridade: str,
    ) -> dict:
        return {
            "query": PIPEFY_UPDATE_FIELDS_VALUES_MUTATION,
            "variables": {
                "input": {
                    "nodeId": card_id,
                    "values": [
                        {
                            "fieldId": "status_cliente",
                            "value": status,
                        },
                        {
                            "fieldId": "prioridade_cliente",
                            "value": prioridade,
                        },
                    ],
                }
            },
        }

    def send_to_pipefy(self, payload: dict) -> dict:
        if not self.token:
            raise RuntimeError("PIPEFY_TOKEN não configurado no .env")

        response = requests.post(
            self.api_url,
            json=payload,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    def simulate_create_card(self, payload: dict) -> dict:
        return {
            "simulated": True,
            "message": "Payload estruturado para criação de card no Pipefy.",
            "payload": payload,
        }

    def simulate_update_card_fields(self, payload: dict) -> dict:
        return {
            "simulated": True,
            "message": "Payload estruturado para atualização do card no Pipefy.",
            "payload": payload,
        }