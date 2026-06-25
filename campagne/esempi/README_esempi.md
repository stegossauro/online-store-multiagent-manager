# Esempi di output — Pipeline marketing a 6 agenti

Questi file mostrano **cosa produce il programma** ([../marketing_agents.py](../marketing_agents.py))
quando viene eseguito, senza bisogno di lanciarlo davvero. Sono dati d'esempio realistici.

## File in questa cartella

| File | Cos'è |
|------|-------|
| `esempio_output.json` | Il file che il programma salva davvero (struttura identica a `campagne_marketing.json`): tutti i campi grezzi di ogni agente per ogni prodotto. |
| `esempio_console.txt` | Cosa vedi a schermo durante l'esecuzione (log dei 6 step + riquadro leggibile). |
| `campagna_scarpe_running.txt` | Brief di campagna pronto da consegnare — prodotto normale. |
| `campagna_set_intimo.txt` | Brief di campagna pronto da consegnare — prodotto adulti (mostra l'eccezione del content safety). |

## Il flusso, in breve

Per ogni prodotto la pipeline produce sempre:

> **[identificazione cliente = sesso-età]** → **campagna social ideale** → **contenuto della pubblicità**

I 6 agenti che lo generano:

1. **SegmentAgent** → mappa i segmenti potenziali per sesso + età
2. **PersonaAgent** → sceglie il cliente più probabile (sesso-età)
3. **CampaignPlannerAgent** → social + metriche per il reach massimo
4. **CreativeAgent** → testi, visual foto/video, didascalia, hashtag, CTA
5. **ContentSafetyAgent** → blocca volgarità/contenuti proibiti (eccezione per i prodotti adulti, es. sexy shop)
6. **SupervisorAgent** → controlla coerenza/logistica e produce il riepilogo

## I due esempi a confronto

| | Scarpe running | Set intimo (sexy shop) |
|---|---|---|
| Cliente | unisex 25-34 | unisex 25-34 |
| Social principale | Instagram (Reel) | Instagram (Carosello) |
| `prodotto_adulti` | `false` | `true` |
| Content safety | ✔ approvato | ✔ approvato **via eccezione** |

Il secondo caso è incluso apposta per dimostrare la regola richiesta: i contenuti a tema
sessuale sono ammessi **solo** se il prodotto stesso è a tema adulto, e comunque restando
non espliciti; volgarità, violenza e illegalità restano sempre vietate.

## Come rigenerare questi output con dati veri

```bash
cd campagne
pip install -r utils/requirements.txt
az login
python3 marketing_agents.py
# inserisci una descrizione prodotto, poi QUIT per uscire
```

Il risultato reale verrà salvato in `campagne/campagne_marketing.json`.
