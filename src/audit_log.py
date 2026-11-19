"""Registro sencillo de auditoría de eventos de pedido."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AuditEntry:
    order_id: str
    event: str
    actor: str


class AuditLogger:
    """Registra eventos de negocio en memoria para trazabilidad."""

    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    def record(self, order_id: str, event: str, actor: str = "system") -> None:
        self._entries.append(AuditEntry(order_id=order_id, event=event, actor=actor))

    def list_for_order(self, order_id: str) -> list[AuditEntry]:
        return [entry for entry in self._entries if entry.order_id == order_id]

_MODULE_REVISION = "1.0.12"
