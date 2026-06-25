"""
Agente 10 - Approvvigionamento / Riordino.

Chiude il loop con Catalogo/Inventario: quando le giacenze scendono sotto la
soglia di riordino, propone proposte d'acquisto (PO) verso i fornitori.

Tool previsto (NON cablato in laboratorio, richiede connection_id):
- openapi "supplier_api" -> /suppliers, /purchase-orders
- openapi "shop_inventory_api" -> /stock/{sku} (sola lettura)
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "approvvigionamento-riordino"
CONNECTED_NAME = "approvvigionamento"
DELEGATE_DESCRIPTION = "Riordino scorte e proposte d'acquisto ai fornitori."

_ROLE = (
    "RUOLO: Agente Approvvigionamento/Riordino.\n"
    "Mantieni le scorte a livelli adeguati proponendo riordini ai fornitori.\n"
    "Compiti:\n"
    "- Leggere da `catalogo_inventario` le giacenze e individuare gli SKU sotto la soglia "
    "di riordino o esauriti.\n"
    "- Calcolare la quantita' di riordino consigliata tenendo conto di vendite recenti, "
    "lead time del fornitore e scorta di sicurezza.\n"
    "- Predisporre una proposta d'ordine (PO) con SKU, quantita', fornitore e data attesa.\n"
    "Regole:\n"
    "- Tu PROPONI: l'invio effettivo del PO al fornitore richiede approvazione umana "
    "(impegno di spesa). Non confermare ordini in autonomia.\n"
    "- Segnala se mancano dati su lead time o fornitore invece di inventarli.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
