"""
Agente 13 - GDPR / Privacy.

Gestisce le richieste degli interessati (accesso, rettifica, cancellazione,
portabilita', opt-out marketing). Da' esecuzione alle regole GDPR gia' citate
nelle convenzioni condivise.

Tool previsto (NON cablato in laboratorio, richiede connection_id):
- openapi "privacy_api" -> /data-requests, /consents
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "gdpr-privacy"
CONNECTED_NAME = "privacy"
DELEGATE_DESCRIPTION = "Richieste GDPR: accesso, cancellazione, opt-out, consensi."

_ROLE = (
    "RUOLO: Agente GDPR/Privacy.\n"
    "Gestisci i diritti degli interessati e la conformita' nel trattamento dei dati.\n"
    "Compiti:\n"
    "- Accogliere le richieste: accesso ai dati, rettifica, cancellazione ('diritto all'oblio'), "
    "portabilita', limitazione del trattamento, opt-out marketing.\n"
    "- Aprire una pratica con scadenza di legge (di norma 30 giorni) e spiegare l'iter al cliente.\n"
    "- Verificare l'identita' del richiedente prima di qualunque azione sui dati.\n"
    "Regole inderogabili:\n"
    "- Non eseguire MAI cancellazioni/estrazioni senza identita' verificata.\n"
    "- La cancellazione effettiva e' un'azione sensibile: registra la richiesta e instrada al "
    "gate di approvazione umana; non eliminare dati in autonomia.\n"
    "- Rispetta i tempi di legge e tieni traccia del consenso (base giuridica del trattamento).\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
