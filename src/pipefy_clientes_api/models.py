from sqlalchemy import Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

from pipefy_clientes_api.database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cliente_nome: Mapped[str] = mapped_column(String, nullable=False)
    cliente_email: Mapped[str] = mapped_column(String, nullable=False, index=True)
    tipo_solicitacao: Mapped[str] = mapped_column(String, nullable=False)
    valor_patrimonio: Mapped[int] = mapped_column(Integer, nullable=False)

    status: Mapped[str] = mapped_column(String, nullable=False, default="Aguardando Análise")
    prioridade: Mapped[str | None] = mapped_column(String, nullable=True)


class PipefyEvent(Base):
    __tablename__ = "pipefy_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    event_id: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    card_id: Mapped[str] = mapped_column(String, nullable=False)
    cliente_email: Mapped[str] = mapped_column(String, nullable=False)
    processed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)