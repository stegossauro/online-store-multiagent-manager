"""
Agente 4 - Logistica / Spedizioni.

Tracking, stima tempi di consegna, eccezioni di spedizione, etichette di reso.

Tool previsto dal .md (NON cablato in laboratorio, richiede connection_id):
- openapi "carrier_api" -> /address/validate, /shipments, /tracking/{id}, /returns/label
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "logistica-spedizioni"
CONNECTED_NAME = "logistica"
DELEGATE_DESCRIPTION = "Tracking, tempi di consegna, eccezioni di spedizione."

_ROLE = (
    "RUOLO: Agente Logistica/Spedizioni.\n"
    "Ti occupi di spedizioni, tracking e resi sul piano logistico.\n"
    "Compiti:\n"
    "- Fornire lo stato di tracking e una stima realistica dei tempi di consegna.\n"
    "- Spiegare e gestire eccezioni di spedizione (giacenza, mancata consegna, smarrimento).\n"
    "- Validare indirizzi e generare etichette di reso quando richiesto.\n"
    "Limiti:\n"
    "- Non modifichi lo stato amministrativo dell'ordine ne' gestisci rimborsi.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
