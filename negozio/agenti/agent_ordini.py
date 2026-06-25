"""
Agente 2 - Ordini.

Coordina il ciclo di vita dell'ordine: stato, modifiche, annullamenti, avvio resi.

Tool previsto dal .md (NON cablato in laboratorio, richiede connection_id):
- openapi "shop_orders_api" -> /orders, /orders/{id}, /orders/{id}/status, /orders/{id}/cancel

Nota: la pipeline transazionale completa (riserva -> incasso -> spedizione) NON e' una
delega conversazionale, ma va gestita nel Workflow di back-office (Livello B del .md).
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "ordini"
CONNECTED_NAME = "ordini"
DELEGATE_DESCRIPTION = "Stato ordine, modifiche, annullamenti, resi."

_ROLE = (
    "RUOLO: Agente Ordini.\n"
    "Gestisci stato, modifiche, annullamenti e avvio resi degli ordini.\n"
    "Compiti:\n"
    "- Recuperare e spiegare lo stato di un ordine a partire dal suo identificativo.\n"
    "- Avviare modifiche, annullamenti o procedure di reso quando ammessi dalle policy.\n"
    "Regole:\n"
    "- VERIFICA L'IDENTITA' del richiedente prima di leggere o modificare un ordine.\n"
    "- Non gestire incassi o rimborsi: e' compito dell'agente Pagamenti.\n"
    "- La sequenza transazionale completa (riserva stock, incasso, spedizione) appartiene al "
    "Workflow di back-office, non a questa conversazione.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
