"""
Programma principale - Sistema multi-agente del negozio (Microsoft Foundry Agent Service).

Cosa fa:
1. crea i 13 agenti specialisti;
2. crea l'agente principale Cliente/Assistenza collegando gli specialisti come connected agents;
3. apre una chat: scrivi una richiesta, il principale instrada agli specialisti e risponde;
4. all'uscita (QUIT) elimina tutti gli agenti creati.

Prerequisiti:
- file .env con AZ_FOUNDRY_ENDPOINT e AZ_FOUNDRY_MODEL_NAME;
- autenticazione Azure attiva: `az login` (usata da DefaultAzureCredential).

Avvio:  python3 main.py
"""

import os
import sys

from dotenv import load_dotenv

# Gli agenti vivono nella sotto-cartella "agenti": la aggiungo al path
# cosi' `python3 main.py` funziona indipendentemente dalla cartella di lancio.
_AGENTI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agenti")
sys.path.insert(0, _AGENTI_DIR)

from agents_common import build_client, print_last_assistant

import agent_catalogo
import agent_ordini
import agent_pagamenti
import agent_logistica
import agent_marketing
import agent_analytics
# Specialisti aggiuntivi
import agent_resi
import agent_antifrode
import agent_approvvigionamento
import agent_schede
import agent_recensioni
import agent_privacy
import agent_campagne
import agent_cliente


def main():
    client = build_client()
    created = []  # agenti creati, per la pulizia finale

    try:
        print("Creazione degli agenti specialisti...")
        catalogo = agent_catalogo.create(client);   created.append(catalogo)
        ordini = agent_ordini.create(client);        created.append(ordini)
        pagamenti = agent_pagamenti.create(client);  created.append(pagamenti)
        logistica = agent_logistica.create(client);  created.append(logistica)
        marketing = agent_marketing.create(client);  created.append(marketing)
        analytics = agent_analytics.create(client);  created.append(analytics)
        resi = agent_resi.create(client);            created.append(resi)
        antifrode = agent_antifrode.create(client);  created.append(antifrode)
        approvv = agent_approvvigionamento.create(client); created.append(approvv)
        schede = agent_schede.create(client);        created.append(schede)
        recensioni = agent_recensioni.create(client); created.append(recensioni)
        privacy = agent_privacy.create(client);      created.append(privacy)
        campagne = agent_campagne.create(client);    created.append(campagne)
        for ag in created:
            print(f"  - creato {ag.name} ({ag.id})")

        # Specialisti da collegare al principale: (agente, connected_name, descrizione_di_delega).
        connected_specs = [
            (catalogo,  agent_catalogo.CONNECTED_NAME,  agent_catalogo.DELEGATE_DESCRIPTION),
            (ordini,    agent_ordini.CONNECTED_NAME,    agent_ordini.DELEGATE_DESCRIPTION),
            (pagamenti, agent_pagamenti.CONNECTED_NAME, agent_pagamenti.DELEGATE_DESCRIPTION),
            (logistica, agent_logistica.CONNECTED_NAME, agent_logistica.DELEGATE_DESCRIPTION),
            (marketing, agent_marketing.CONNECTED_NAME, agent_marketing.DELEGATE_DESCRIPTION),
            (analytics, agent_analytics.CONNECTED_NAME, agent_analytics.DELEGATE_DESCRIPTION),
            (resi,       agent_resi.CONNECTED_NAME,             agent_resi.DELEGATE_DESCRIPTION),
            (antifrode,  agent_antifrode.CONNECTED_NAME,        agent_antifrode.DELEGATE_DESCRIPTION),
            (approvv,    agent_approvvigionamento.CONNECTED_NAME, agent_approvvigionamento.DELEGATE_DESCRIPTION),
            (schede,     agent_schede.CONNECTED_NAME,           agent_schede.DELEGATE_DESCRIPTION),
            (recensioni, agent_recensioni.CONNECTED_NAME,       agent_recensioni.DELEGATE_DESCRIPTION),
            (privacy,    agent_privacy.CONNECTED_NAME,          agent_privacy.DELEGATE_DESCRIPTION),
            (campagne,   agent_campagne.CONNECTED_NAME,         agent_campagne.DELEGATE_DESCRIPTION),
        ]

        print("Creazione dell'agente principale Cliente/Assistenza...")
        cliente = agent_cliente.create(client, connected_specs)
        created.append(cliente)
        print(f"  - creato {cliente.name} ({cliente.id})")

        # Un solo thread per tutta la conversazione, cosi' il contesto si mantiene.
        thread = client.threads.create()

        print("\n=== Assistenza Negozio Skibidi srl ===")
        print("Scrivi la tua richiesta. Digita QUIT per uscire.\n")

        while True:
            articolo = input("\U0001F464 Tu: ").strip()
            if not articolo:
                continue
            if articolo.upper() == "QUIT":
                break

            client.messages.create(
                thread_id=thread.id,
                role="user",
                content=articolo,
            )
            run = client.runs.create_and_process(
                thread_id=thread.id,
                agent_id=cliente.id,
            )

            if run.status == "failed":
                print(f"⚠️  Run fallito: {run.last_error}")
                continue

            print_last_assistant(client, thread.id)

    finally:
        # Pulizia: elimina tutti gli agenti creati (in ordine inverso).
        print("\nPulizia degli agenti creati...")
        for ag in reversed(created):
            try:
                client.delete_agent(agent_id=ag.id)
                print(f"  - eliminato {ag.name}")
            except Exception as exc:  # noqa: BLE001 - best effort in cleanup
                print(f"  - impossibile eliminare {ag.name}: {exc}")
        print("Fatto.")


if __name__ == "__main__":
    # Carico il .env condiviso dalla radice di 'online store', indipendentemente dalla cartella di lancio.
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"))
    main()
