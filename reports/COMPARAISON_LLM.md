# Comparaison des LLM locaux — 20 décembre 2026

Aucun nouvel appel Qwen, Llama ou Mistral. RAM 2 679,52 Mo à 16:57:28, sous 8 000 Mo. JSON Qwen historiques non réécrits.

## Preuves existantes, conditions différentes

| Modèle | Preuve | Temps | Note |
| --- | --- | ---: | --- |
| Qwen `qwen2.5:1.5b` | `results\qwen_from_f_2026-12-20.json` | 9,609 s | JSON facture, `due_date` absent de la réponse |
| Llama `llama3.2:1b` | `results\llama_inference_2026-12-20_final.json` | 9,185 s | totaux `null` alors que les montants sont dans le texte |
| Mistral `mistral:7b` | `results\mistral_install_blocked_2026-12-20_1656.json` | aucun | non installé |

Les prompts et le grounding n’étaient pas identiques. Aucun modèle n’est déclaré meilleur. Qwen reste le défaut.
