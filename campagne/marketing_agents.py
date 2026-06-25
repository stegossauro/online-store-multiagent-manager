"""
Pipeline di marketing a 6 agenti (orchestrazione manuale su Azure AI Foundry).

Flusso, per ogni prodotto descritto dall'utente:

  1) SegmentAgent      -> mappa i potenziali segmenti di clienti per SESSO ed ETA'
  2) PersonaAgent      -> sceglie il cliente piu' probabile (sesso-eta') per quel prodotto
  3) CampaignPlanner   -> definisce la migliore campagna social (rete + metriche) per il reach
  4) CreativeAgent     -> attua la campagna: testi, descrizioni foto/video, didascalie, CTA
  5) ContentSafety     -> verifica che non ci siano parolacce o contenuti proibiti/sessuali
                          (tollerati SOLO se il prodotto stesso e' a tema adulto, es. sexy shop)
  6) SupervisorAgent   -> coordina logistica e coerenza tra gli agenti e produce il riepilogo

Output richiesto, per ogni prodotto:
  [identificazione cliente = sesso-eta'] -> campagna social ideale -> contenuto della pubblicita'

L'orchestrazione e' MANUALE: e' questo codice Python a decidere l'ordine delle chiamate,
a costruire i messaggi che passano da un agente all'altro e a gestire la logica di
ri-scrittura quando il content safety boccia il contenuto. Non c'e' un agente-LLM che
decide al posto nostro quale agente invocare.
"""

import os
import json
from datetime import datetime
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import ListSortOrder
from dotenv import load_dotenv

# I 6 agenti della pipeline, ciascuno nel proprio file dentro la cartella 'agents'.
from agents import (
    agent_segment,
    agent_persona,
    agent_planner,
    agent_creative,
    agent_safety,
    agent_supervisor,
)


# Il file di output viene salvato accanto a questo script, così il percorso
# funziona su qualsiasi macchina (niente path assoluti cablati).
OUTPUT_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "campagne_marketing.json",
)


# ---------------------------------------------------------------------------
# Utility di I/O e parsing
# ---------------------------------------------------------------------------
def carica_storico():
    """Carica lo storico esistente dal file JSON, se presente."""
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []


def salva_storico(storico):
    """Salva lo storico aggiornato nel file JSON."""
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(storico, f, ensure_ascii=False, indent=2)


def estrai_testo_risposta(message):
    """Estrae il testo dal primo blocco di contenuto del messaggio assistant."""
    for block in message.content:
        if hasattr(block, "text"):
            txt = getattr(block, "text")
            if hasattr(txt, "value"):
                return txt.value
            return str(txt)
        elif isinstance(block, dict):
            if "text" in block:
                t = block.get("text")
                if isinstance(t, dict) and "value" in t:
                    return t["value"]
                return str(t)
            return str(block)
        else:
            return str(block)
    return None


def parse_risposta_json(testo_risposta):
    """
    Tenta di parsare la risposta dell'agente come JSON.
    Se fallisce (es. l'agente ha aggiunto testo extra o backtick), ritorna un
    dict con il testo grezzo nel campo 'raw'.
    """
    try:
        testo_pulito = testo_risposta.strip()
        if testo_pulito.startswith("```"):
            testo_pulito = testo_pulito.split("```")[1]
            if testo_pulito.startswith("json"):
                testo_pulito = testo_pulito[4:]
        return json.loads(testo_pulito.strip())
    except (json.JSONDecodeError, IndexError):
        return {"raw": testo_risposta}


def chiama_agente(agents_client, agent_id, messaggio_input):
    """
    Cuore dell'orchestrazione manuale: crea un thread nuovo, invia un messaggio
    a un agente specifico, attende il completamento del run e ritorna la risposta
    già parsata come dict.

    Ritorna una tupla (dati_strutturati, info_run) dove info_run contiene i
    metadati utili per il log/JSON (thread_id, run_id, status).
    """
    thread = agents_client.threads.create()

    agents_client.messages.create(
        thread_id=thread.id,
        role="user",
        content=messaggio_input,
    )

    run = agents_client.runs.create_and_process(
        thread_id=thread.id,
        agent_id=agent_id,
    )

    info_run = {
        "thread_id": thread.id,
        "run_id": run.id,
        "status": str(run.status),
    }

    if run.status == "failed":
        info_run["error"] = str(run.last_error)
        return None, info_run

    messages = agents_client.messages.list(
        thread_id=thread.id,
        order=ListSortOrder.ASCENDING,
    )

    testo_risposta = None
    for message in messages:
        if message.role == "assistant":
            testo_risposta = estrai_testo_risposta(message)

    if testo_risposta is None:
        return None, info_run

    return parse_risposta_json(testo_risposta), info_run


# ---------------------------------------------------------------------------
# Definizione dei 6 agenti
# ---------------------------------------------------------------------------
def crea_agenti(agents_client, model_name):
    """
    Crea i 6 agenti della pipeline (ciascuno definito nel proprio file) e li
    ritorna in un dizionario. Ogni agente risponde SOLO con un oggetto JSON.
    """
    return {
        "segment": agent_segment.create(agents_client, model_name),
        "persona": agent_persona.create(agents_client, model_name),
        "planner": agent_planner.create(agents_client, model_name),
        "creative": agent_creative.create(agents_client, model_name),
        "safety": agent_safety.create(agents_client, model_name),
        "supervisor": agent_supervisor.create(agents_client, model_name),
    }


# ---------------------------------------------------------------------------
# Stampa leggibile del risultato nel formato richiesto
# ---------------------------------------------------------------------------
def stampa_risultato(persona, planner, creative, riepilogo):
    """Stampa il risultato nel formato: cliente -> campagna social -> contenuto."""
    ident = (persona or {}).get("identificazione_cliente") or (
        f"{(persona or {}).get('sesso', '?')} {(persona or {}).get('fascia_eta', '?')}"
    )

    print("\n" + "=" * 60)
    print(f"👤 IDENTIFICAZIONE CLIENTE : {ident}")
    if planner:
        secondari = ", ".join(planner.get("social_secondari", []) or [])
        print(f"📣 CAMPAGNA SOCIAL IDEALE  : {planner.get('social_principale', '?')}"
              f" ({planner.get('formato_contenuto', '?')})")
        if secondari:
            print(f"   social di supporto      : {secondari}")
        metriche = ", ".join(planner.get("metriche_chiave", []) or [])
        if metriche:
            print(f"   metriche per il reach   : {metriche}")
    if creative:
        print("📝 CONTENUTO DELLA PUBBLICITA':")
        print(f"   Titolo     : {creative.get('titolo', '')}")
        print(f"   Testo      : {creative.get('testo_principale', '')}")
        print(f"   Visual     : {creative.get('descrizione_visual', '')}")
        print(f"   Didascalia : {creative.get('didascalia', '')}")
        hashtag = " ".join(creative.get("hashtag", []) or [])
        if hashtag:
            print(f"   Hashtag    : {hashtag}")
        print(f"   CTA        : {creative.get('cta', '')}")
    if riepilogo:
        print("-" * 60)
        print(f"🧭 SUPERVISORE: {riepilogo.get('contenuto_pubblicita', '')}")
    print("=" * 60 + "\n")


# ---------------------------------------------------------------------------
# Orchestrazione di un singolo prodotto
# ---------------------------------------------------------------------------
def elabora_prodotto(agents_client, agenti, articolo):
    """
    Esegue l'intera pipeline a 6 agenti per un prodotto e ritorna il record
    completo (None se un passo critico fallisce in modo irrecuperabile).
    """
    sub_agent_calls = []  # log di debug delle chiamate agli agenti

    def _log(nome, info):
        sub_agent_calls.append({"agente": nome, "info_run": info})

    # --- STEP 1: Segmentazione --------------------------------------------
    segmenti, info = chiama_agente(agents_client, agenti["segment"].id, articolo)
    _log("segment_agent", info)
    print(f"[1/6] segment_agent     -> status: {info['status']}")
    if segmenti is None:
        print(f"  Errore: {info.get('error', 'risposta vuota')}")
        return None, sub_agent_calls

    prodotto_adulti = bool(segmenti.get("prodotto_adulti", False))

    # --- STEP 2: Identificazione cliente ----------------------------------
    msg_persona = (
        f"Descrizione prodotto: {articolo}\n\n"
        f"Segmenti potenziali individuati:\n"
        f"{json.dumps(segmenti, ensure_ascii=False, indent=2)}"
    )
    persona, info = chiama_agente(agents_client, agenti["persona"].id, msg_persona)
    _log("persona_agent", info)
    print(f"[2/6] persona_agent     -> status: {info['status']}")
    if persona is None:
        print(f"  Errore: {info.get('error', 'risposta vuota')}")
        return None, sub_agent_calls

    # --- STEP 3: Pianificazione campagna ----------------------------------
    msg_planner = (
        f"Descrizione prodotto: {articolo}\n\n"
        f"Cliente ideale:\n{json.dumps(persona, ensure_ascii=False, indent=2)}"
    )
    planner, info = chiama_agente(agents_client, agenti["planner"].id, msg_planner)
    _log("planner_agent", info)
    print(f"[3/6] planner_agent     -> status: {info['status']}")
    if planner is None:
        print(f"  Errore: {info.get('error', 'risposta vuota')}")
        return None, sub_agent_calls

    # --- STEP 4: Attuazione (contenuto creativo) --------------------------
    msg_creative = (
        f"Descrizione prodotto: {articolo}\n\n"
        f"Cliente ideale:\n{json.dumps(persona, ensure_ascii=False, indent=2)}\n\n"
        f"Piano della campagna:\n{json.dumps(planner, ensure_ascii=False, indent=2)}"
    )
    creative, info = chiama_agente(agents_client, agenti["creative"].id, msg_creative)
    _log("creative_agent", info)
    print(f"[4/6] creative_agent    -> status: {info['status']}")
    if creative is None:
        print(f"  Errore: {info.get('error', 'risposta vuota')}")
        return None, sub_agent_calls

    # --- STEP 5: Content safety (con eventuale 1 ri-scrittura) ------------
    def _verifica_safety(contenuto):
        msg = (
            f"prodotto_adulti: {prodotto_adulti}\n"
            f"Descrizione prodotto: {articolo}\n\n"
            f"Contenuto da verificare:\n"
            f"{json.dumps(contenuto, ensure_ascii=False, indent=2)}"
        )
        return chiama_agente(agents_client, agenti["safety"].id, msg)

    safety, info = _verifica_safety(creative)
    _log("safety_agent", info)
    print(f"[5/6] safety_agent      -> status: {info['status']}")

    revisione_manuale = False
    if safety is None:
        print(f"  Errore: {info.get('error', 'risposta vuota')}")
        revisione_manuale = True
    elif not safety.get("approvato", False):
        print("  ⚠ Contenuto non approvato, richiedo una correzione al creative_agent...")
        msg_fix = (
            f"Descrizione prodotto: {articolo}\n\n"
            f"Cliente ideale:\n{json.dumps(persona, ensure_ascii=False, indent=2)}\n\n"
            f"Piano della campagna:\n{json.dumps(planner, ensure_ascii=False, indent=2)}\n\n"
            f"Il contenuto precedente NON e' stato approvato dal content safety. "
            f"Correggilo per risolvere questi problemi:\n"
            f"{json.dumps(safety.get('problemi_rilevati', []), ensure_ascii=False)}\n\n"
            f"Suggerimenti: {safety.get('suggerimenti_correzione', '')}"
        )
        creative_fix, info_fix = chiama_agente(agents_client, agenti["creative"].id, msg_fix)
        _log("creative_agent (correzione)", info_fix)
        print(f"  creative_agent (correzione) -> status: {info_fix['status']}")
        if creative_fix is not None:
            creative = creative_fix
            # Ri-verifica una sola volta il contenuto corretto.
            safety, info_re = _verifica_safety(creative)
            _log("safety_agent (ri-verifica)", info_re)
            print(f"  safety_agent (ri-verifica)  -> status: {info_re['status']}")
            if safety is None or not safety.get("approvato", False):
                revisione_manuale = True
        else:
            revisione_manuale = True

    # --- STEP 6: Supervisione e riepilogo ---------------------------------
    msg_supervisor = (
        f"Descrizione prodotto: {articolo}\n\n"
        f"Output segmentazione:\n{json.dumps(segmenti, ensure_ascii=False)}\n\n"
        f"Cliente ideale:\n{json.dumps(persona, ensure_ascii=False)}\n\n"
        f"Piano campagna:\n{json.dumps(planner, ensure_ascii=False)}\n\n"
        f"Contenuto creativo:\n{json.dumps(creative, ensure_ascii=False)}\n\n"
        f"Esito content safety:\n{json.dumps(safety, ensure_ascii=False)}"
    )
    supervisione, info = chiama_agente(agents_client, agenti["supervisor"].id, msg_supervisor)
    _log("supervisor_agent", info)
    print(f"[6/6] supervisor_agent  -> status: {info['status']}")

    riepilogo = (supervisione or {}).get("riepilogo_finale", {})

    record = {
        "timestamp": datetime.now().isoformat(),
        "prodotto_input": articolo,
        "sub_agent_calls": sub_agent_calls,
        "risultato": {
            "segmentazione": segmenti,
            "cliente_ideale": persona,
            "campagna": planner,
            "contenuto": creative,
            "content_safety": safety,
            "supervisione": supervisione,
            "revisione_manuale_consigliata": revisione_manuale,
        },
    }

    stampa_risultato(persona, planner, creative, riepilogo)
    return record, sub_agent_calls


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    AZ_FOUNDRY_ENDPOINT = os.getenv("AZ_FOUNDRY_ENDPOINT")
    # Coerente con agents_common.py del progetto: default a gpt-4.1-mini.
    AZ_FOUNDRY_MODEL_NAME = os.getenv("AZ_FOUNDRY_MODEL_NAME", "gpt-4.1-mini")
    if not AZ_FOUNDRY_ENDPOINT:
        raise ValueError("AZ_FOUNDRY_ENDPOINT environment variable is required (controlla il .env)")

    agents_client = AgentsClient(
        endpoint=AZ_FOUNDRY_ENDPOINT,  # type: ignore
        credential=DefaultAzureCredential(),  # az login !!
    )

    agenti = None
    try:
        agenti = crea_agenti(agents_client, str(AZ_FOUNDRY_MODEL_NAME))
        storico = carica_storico()

        while True:
            articolo = input("Inserisci la descrizione del prodotto: (QUIT per uscire) ")
            if articolo.upper() == "QUIT":
                break
            if not articolo.strip():
                continue

            record, _ = elabora_prodotto(agents_client, agenti, articolo)
            if record is None:
                print("  Pipeline interrotta per questo prodotto.\n")
                continue

            storico.append(record)
            salva_storico(storico)
            print(f"✓ Salvato in {OUTPUT_FILE}\n")

    finally:
        # Cancella sempre gli agenti creati, anche in caso di errore o Ctrl+C.
        if agenti:
            for nome, agent in agenti.items():
                if agent is not None:
                    try:
                        agents_client.delete_agent(agent_id=agent.id)
                    except Exception as e:
                        print(f"Errore durante la cancellazione dell'agente {nome}: {e}")
            print("Agenti eliminati.")


if __name__ == "__main__":
    # Carica le variabili d'ambiente dal .env condiviso nella radice di 'online store',
    # a prescindere dalla cartella da cui si lancia lo script.
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    load_dotenv(env_path)
    main()
