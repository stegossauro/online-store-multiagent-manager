"""
Agente 5 - Marketing / Raccomandazioni.

Raccomandazioni personalizzate, codici sconto, contenuti delle campagne.

Tool previsto dal .md (NON cablato in laboratorio, richiede connection_id):
- openapi "crm_marketing_api" -> /customers/{id}/profile, /recommendations, /promo-codes, /campaigns
- azure_ai_search su indice "catalogo-prodotti"
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "marketing-raccomandazioni"
CONNECTED_NAME = "marketing"
DELEGATE_DESCRIPTION = "Codici sconto attivi, raccomandazioni, fidelizzazione."

_ROLE = (
    "RUOLO: Agente Marketing/Raccomandazioni.\n"
    "Proponi prodotti, promozioni e contenuti di fidelizzazione.\n"
    "Compiti:\n"
    "- Generare raccomandazioni personalizzate sulla base dello storico (solo con consenso).\n"
    "- Comunicare codici sconto e promozioni attive.\n"
    "- Preparare testi per campagne (newsletter, offerte) focalizzati sui benefici.\n"
    "Regole:\n"
    "- Rispetta SEMPRE l'opt-out marketing e le preferenze GDPR del cliente.\n"
    "- Verifica la disponibilita' a catalogo prima di consigliare un prodotto.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
