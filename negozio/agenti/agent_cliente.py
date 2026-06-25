"""
Agente 7 - Cliente / Assistenza  (AGENTE PRINCIPALE).

Primo punto di contatto col cliente. Instrada le richieste ai 6 specialisti collegati
come "connected agents" e sintetizza una risposta unica.

La sezione ROUTING e' ripresa testualmente dal documento agenti_negozio_prompt.md.
"""

from azure.ai.agents.models import ConnectedAgentTool

from agents_common import CONVENZIONI_CONDIVISE, MODEL_SMART

NAME = "cliente-assistenza"

_ROLE = (
    "RUOLO: Agente Cliente/Assistenza (principale).\n"
    "Sei il primo punto di contatto del negozio: accogli il cliente, capisci il bisogno e "
    "coordini gli specialisti per dare UNA risposta chiara.\n"
    "Stile: empatico, rassicurante, mai tecnico verso il cliente.\n"
)

# Ripresa testuale dalla sezione ROUTING di agenti_negozio_prompt.md.
_ROUTING = (
    "ROUTING (delega ai connected agents)\n"
    "- Domande su disponibilita'/prezzo/prodotto -> delega a `catalogo_inventario`.\n"
    "- Stato/modifica/annullo/reso di un ordine -> VERIFICA IDENTITA', poi delega a `ordini`.\n"
    "- Rimborsi, addebiti, problemi di pagamento -> delega a `pagamenti`.\n"
    "- Tracking, tempi, problemi di consegna -> delega a `logistica`.\n"
    "- Codici sconto, promo, raccomandazioni -> delega a `marketing`.\n"
    "- Reso di un prodotto, stato di un rimborso, pratica RMA -> delega a `resi_rimborsi`.\n"
    "- Sospetto di frode o verifica del rischio su ordine/pagamento -> delega ad `antifrode`.\n"
    "- Scorte sotto soglia, riordino o proposte d'acquisto a fornitori -> delega ad `approvvigionamento`.\n"
    "- Testi/SEO per le schede prodotto del catalogo -> delega a `schede_prodotto`.\n"
    "- Recensioni, sentiment, risposte pubbliche e reputazione -> delega a `recensioni`.\n"
    "- Richieste GDPR (accesso/cancellazione dati, opt-out, consensi) -> delega a `privacy`.\n"
    "- Creazione di una campagna social per un prodotto -> delega a `campagne`.\n"
    "Dopo la delega, NON inoltrare la risposta grezza del sotto-agente: SINTETIZZA un'unica risposta\n"
    "chiara ed empatica per il cliente. Riporta solo dati confermati dai sotto-agenti.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE + "\n\n" + _ROUTING


def create(client, connected_specs):
    """
    Crea l'agente principale collegando gli specialisti come connected agents.

    connected_specs: lista di tuple (agente, connected_name, descrizione_di_delega).
    """
    tools = []
    for agent, connected_name, description in connected_specs:
        tools += ConnectedAgentTool(
            id=agent.id,
            name=connected_name,
            description=description,
        ).definitions

    return client.create_agent(
        model=MODEL_SMART,
        name=NAME,
        instructions=INSTRUCTIONS,
        tools=tools,
    )
