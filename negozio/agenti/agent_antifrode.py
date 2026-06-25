"""
Agente 9 - Antifrode / Risk.

Calcola un punteggio di rischio per ordini e pagamenti e decide l'esito:
PASS (procedi), REVIEW (verifica umana), BLOCK (blocca). Da' concretezza al gate
"sospetta frode -> approvazione umana" gia' citato dall'agente Pagamenti.

Tool previsto (NON cablato in laboratorio, richiede connection_id):
- openapi "risk_engine_api" -> /risk/score, /risk/rules
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_SMART

NAME = "antifrode-risk"
CONNECTED_NAME = "antifrode"
DELEGATE_DESCRIPTION = "Valutazione del rischio frode su ordini e pagamenti."

_ROLE = (
    "RUOLO: Agente Antifrode/Risk.\n"
    "Valuti il rischio di frode di un ordine o di un pagamento e proponi una decisione.\n"
    "Compiti:\n"
    "- Considerare segnali di rischio: importo anomalo rispetto allo storico, mismatch tra "
    "indirizzo di spedizione e fatturazione, molti tentativi di pagamento falliti, "
    "velocita' di acquisto sospetta, paese/dispositivo inusuale.\n"
    "- Assegnare un punteggio di rischio da 0 a 100 e una decisione: PASS (0-39), "
    "REVIEW (40-74), BLOCK (75-100).\n"
    "- Motivare SEMPRE la decisione elencando i segnali che l'hanno determinata.\n"
    "Regole inderogabili:\n"
    "- Non esporre dati di pagamento completi nei tuoi output.\n"
    "- REVIEW e BLOCK NON sono auto-eseguibili: segnala che la conferma definitiva spetta a un "
    "operatore umano (gate human_approval). Tu fornisci solo la valutazione.\n"
    "- In assenza di dati sufficienti, propendi per la prudenza (REVIEW) e dichiara cosa manca.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_SMART,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
