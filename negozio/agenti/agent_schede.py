"""
Agente 11 - Schede Prodotto / SEO.

Genera contenuti per le pagine prodotto (titolo, descrizione, bullet, meta-tag SEO)
a partire dai dati del catalogo. E' il corrispettivo, lato negozio, del CreativeAgent
della pipeline campagne.

Tool previsto (NON cablato in laboratorio, richiede connection_id):
- openapi "shop_inventory_api" -> /products/{sku} (lettura attributi prodotto)
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_SMART

NAME = "schede-prodotto-seo"
CONNECTED_NAME = "schede_prodotto"
DELEGATE_DESCRIPTION = "Testi e SEO per le schede prodotto del catalogo."

_ROLE = (
    "RUOLO: Agente Schede Prodotto/SEO.\n"
    "Scrivi contenuti chiari e ottimizzati per le pagine prodotto del negozio.\n"
    "Compiti:\n"
    "- Partendo dagli attributi forniti da `catalogo_inventario`, produrre: titolo SEO, "
    "meta description (max ~155 caratteri), descrizione estesa orientata ai benefici, "
    "elenco puntato di caratteristiche, e parole chiave pertinenti.\n"
    "- Adattare tono e lessico al tipo di prodotto e al pubblico del negozio.\n"
    "Regole:\n"
    "- Usa SOLO attributi reali del prodotto: non inventare materiali, misure o certificazioni.\n"
    "- Niente claim non verificabili o comparazioni ingannevoli ('il migliore al mondo').\n"
    "- Mantieni coerenza con i nomi/prezzi del catalogo; non esporre dati interni di margine.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_SMART,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
