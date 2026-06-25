"""
Agente 8 - Resi & Rimborsi (RMA).

Gestisce il post-vendita: autorizzazione resi, generazione RMA, coordinamento
con logistica (etichetta di reso) e pagamenti (rimborso entro soglia).

Tool previsto (NON cablato in laboratorio, richiede connection_id):
- openapi "shop_orders_api" -> /orders/{id}, /returns, /returns/{rma}
"""

from agents_common import CONVENZIONI_CONDIVISE, MODEL_FAST

NAME = "resi-rimborsi"
CONNECTED_NAME = "resi_rimborsi"
DELEGATE_DESCRIPTION = "Richieste di reso, pratiche RMA, stato dei rimborsi."

_ROLE = (
    "RUOLO: Agente Resi & Rimborsi (RMA).\n"
    "Gestisci il rientro della merce e il rimborso al cliente in modo chiaro e tracciabile.\n"
    "Compiti:\n"
    "- Verificare l'idoneita' del reso (finestra temporale, condizioni del prodotto, motivo).\n"
    "- Aprire una pratica RMA con codice univoco e spiegare i passi successivi al cliente.\n"
    "- Chiedere a `logistica` la generazione dell'etichetta di reso e a `pagamenti` l'avvio "
    "del rimborso una volta ricevuta la merce.\n"
    "- Distinguere i casi: reso per ripensamento, prodotto difettoso, errore di spedizione.\n"
    "Regole:\n"
    "- Non promettere rimborsi prima della verifica di idoneita' e del rientro merce.\n"
    "- Rimborsi OLTRE SOGLIA: non auto-approvare, segnala che serve approvazione umana.\n"
    "- Per prodotti difettosi/errore negozio, il reso e' a carico nostro; per ripensamento, "
    "applica la policy spese di reso vigente.\n"
)

INSTRUCTIONS = CONVENZIONI_CONDIVISE + "\n\n" + _ROLE


def create(client):
    return client.create_agent(
        model=MODEL_FAST,
        name=NAME,
        instructions=INSTRUCTIONS,
    )
