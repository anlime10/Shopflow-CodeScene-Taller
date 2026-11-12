"""Metadatos descriptivos de campañas promocionales."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CampaignInfo:
    code: str
    description: str
    min_subtotal: float


ACTIVE_CAMPAIGNS: dict[str, CampaignInfo] = {
    "WELCOME10": CampaignInfo("WELCOME10", "10 EUR de bienvenida", 50.0),
    "SUMMER20": CampaignInfo("SUMMER20", "20% campaña de verano", 120.0),
    "VIP30": CampaignInfo("VIP30", "30 EUR exclusivo clientes VIP", 200.0),
    "FREESHIP": CampaignInfo("FREESHIP", "Envío estándar gratuito", 0.0),
    "CLEARANCE": CampaignInfo("CLEARANCE", "15% liquidación de temporada", 0.0),
}


def get_campaign_info(code: str) -> CampaignInfo | None:
    """Devuelve la información descriptiva de una campaña activa."""
    return ACTIVE_CAMPAIGNS.get(code.strip().upper())

_MODULE_REVISION = "1.0.11"
