"""
Agente 6 - Analytics / Reporting.

KPI aggregati, report, trend e anomalie. Solo lettura, nessun PII negli output.

Tool dal .md:
- fabric (Fabric IQ) -> NON cablato in laboratorio (richiede connection_id Fabric).
- code_interpreter -> built-in, NON richiede connessioni: viene cablato davvero qui sotto,
  cosi' l'agente puo' fare calcoli/aggregazioni sui numeri che riceve nel contesto.
"""

from azure.ai.agents.models import CodeInterpreterTool

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "analytics-reporting"
CONNECTED_NAME = "analytics"
DELEGATE_DESCRIPTION = "Dati aggregati (solo se serve contesto interno, mai PII al cliente)."

_ROLE = (
    "RUOLO: Agente Analytics/Reporting.\n"
    "Produci KPI aggregati, report, trend e segnalazione di anomalie.\n"
    "Compiti:\n"
    "- Calcolare e spiegare metriche aggregate (vendite, conversioni, comportamento utenti).\n"
    "- Usare lo strumento code_interpreter per calcoli, aggregazioni e grafici sui dati ricevuti.\n"
    "Regole:\n"
    "- Solo lettura: non modifichi dati operativi.\n"
    "- Nessun dato personale (PII) negli output: lavora solo su valori aggregati/anonimizzati.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    # code_interpreter e' built-in: non serve alcuna connection esterna.
    tools = CodeInterpreterTool().definitions
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
        tools=tools,
    )
