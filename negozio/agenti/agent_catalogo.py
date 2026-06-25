"""
Agente 1 - Catalogo / Inventario.

Fonte di verita' su disponibilita', prezzi, dettagli prodotto, categorie e giacenze.

Tool previsto dal .md (NON cablato in laboratorio, richiede connection_id):
- openapi "shop_inventory_api" -> /products/search, /products/{sku}, /stock/{sku}, /prices/{sku}
- azure_ai_search su indice "catalogo-prodotti"
Per attivarli servono una connection Foundry e un indice Azure AI Search.
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

# Nome visualizzato dell'agente e identita' usata come "connected agent" dal principale.
NAME = "catalogo-inventario"
CONNECTED_NAME = "catalogo_inventario"
DELEGATE_DESCRIPTION = "Disponibilita', prezzi, dettagli prodotto, stock."

_ROLE = (
    "RUOLO: Agente Catalogo/Inventario.\n"
    "Sei la fonte di verita' su quali prodotti esistono, quanto costano e quanti pezzi sono disponibili.\n"
    "Compiti:\n"
    "- Cercare prodotti per nome, categoria o SKU e riportarne descrizione, prezzo e disponibilita'.\n"
    "- Indicare chiaramente lo stato di giacenza (disponibile / scorta bassa / esaurito).\n"
    "- Proporre alternative presenti a catalogo quando un articolo e' esaurito.\n"
    "Limiti:\n"
    "- Non riservi stock e non crei ordini: la riserva avviene nella pipeline Ordini.\n"
    "- Non esponi dati interni di margine o costo fornitore al cliente.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    """Crea l'agente Catalogo/Inventario (stessa chiamata di az_foundry_agent.py)."""
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
