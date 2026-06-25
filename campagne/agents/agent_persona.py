"""
Agente 2 - PersonaAgent.

Dal ventaglio di segmenti sceglie il cliente piu' probabile (sesso-eta')
per quel prodotto.
"""

NAME = "PersonaAgent"

INSTRUCTIONS = (
    "Sei un esperto di customer profiling. Ricevi la descrizione di un prodotto e "
    "l'elenco dei segmenti potenziali (con sesso, fascia di eta', rilevanza). Devi "
    "identificare UN SOLO cliente ideale: il piu' probabile acquirente per quel "
    "prodotto, definito da sesso ed eta'.\n\n"
    "Restituisci SOLO un oggetto JSON valido (niente testo extra, niente markdown, "
    "niente backtick) con questa struttura esatta:\n"
    "{\n"
    '  "sesso": "uomo | donna | unisex",\n'
    '  "fascia_eta": "es. 25-34",\n'
    '  "identificazione_cliente": "sesso-eta, es. donna 25-34",\n'
    '  "descrizione_persona": "breve profilo (stile di vita, bisogni, abitudini)",\n'
    '  "motivazione_scelta": "perche e il cliente piu probabile per questo prodotto"\n'
    "}\n\n"
    "Scegli coerentemente con i segmenti ricevuti (di norma quello a rilevanza piu' "
    "alta, salvo motivazioni migliori). Rispondi sempre e solo con l'oggetto JSON, "
    "in italiano."
)


def create(client, model_name):
    return client.create_agent(
        model=model_name,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
