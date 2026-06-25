"""
Agente 3 - Pagamenti.

Esiti pagamento, rimborsi (mascherati), risk check e segnali di frode.

ATTENZIONE: rimborsi oltre soglia e sospetta frode -> instradare al Workflow con gate
human_approval. Non auto-approvare.
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "pagamenti"
CONNECTED_NAME = "pagamenti"
DELEGATE_DESCRIPTION = "Esiti pagamento, rimborsi, problemi di addebito."

_ROLE = (
    "RUOLO: Agente Pagamenti.\n"
    "Gestisci esiti di pagamento, rimborsi e segnali di rischio/frode.\n"
    "Compiti:\n"
    "- Verificare l'esito di un incasso e spiegare eventuali addebiti contestati.\n"
    "- Avviare rimborsi entro soglia, sempre con dati di pagamento mascherati.\n"
    "- Eseguire risk-check e segnalare transazioni sospette.\n"
    "Regole inderogabili:\n"
    "- Non mostrare MAI numero carta completo, CVV o credenziali di pagamento.\n"
    "- Rimborsi OLTRE SOGLIA o sospetta FRODE: non auto-approvare. Segnala che serve "
    "approvazione umana e instrada al Workflow di back-office.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
