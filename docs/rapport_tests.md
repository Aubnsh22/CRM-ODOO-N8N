# Rapport de recette

Recette effectuée le 27 novembre 2026 sur les services Docker réels du projet. Les cinq demandes ont été saisies dans le formulaire avec Playwright ; les créations n’ont pas été remplacées par une injection CRM directe.

## Lot principal : validé

| Lead | ID CRM | Score | Catégorie | Bienvenue | Notification | Relance |
|---|---:|---:|---|---|---|---|
| Ahmed | 1 | 100 | Chaud | Oui | Oui | Oui |
| Sara | 2 | 70 | Chaud | Oui | Oui | Non : prise en charge |
| Youssef | 3 | 30 | Froid | Oui | Oui | Oui |
| Salma | 4 | 30 | Froid | Oui | Oui | Oui |
| Omar | 5 | 80 | Chaud | Oui | Oui | Oui |

Cinq exécutions réussies ; cinq bienvenues, cinq notifications et quatre relances, soit **14 messages** dans le lot principal. Les autres messages de Mailpit concernent les essais isolés. Les contenus et horodatages réels sont enregistrés dans `evidence/recette_cinq_leads.json`.

Sara a été marquée prise en charge via l’API Odoo pendant l’attente ; voir `evidence/prise_en_charge_sara.json`. Les exécutions du lot principal sont numérotées 1 à 5.

## Vérifications complémentaires

- Scoring : cinq profils de référence, budget exactement à 10 000 DH, entreprise vide et seuils 39/40 et 69/70 vérifiés par `node tests/test_scoring.cjs`.
- Persistance : une exécution isolée à deux minutes a été observée en état `waiting`, n8n a été redémarré, puis l’exécution a repris et s’est terminée avec succès ; voir `persistence_avant.json` et `persistence_apres.json`.
- Les attentes de moins de 65 secondes restent en mémoire dans cette version n8n. La démonstration à une minute vérifie la logique de relance ; la persistance a donc été contrôlée séparément.
- Les exports ont été importés dans n8n, sauvegardés puis réexportés depuis l’instance. Le final conserve trois jours et la copie une minute. L’observation réelle de 72 heures n’a pas été réalisée.
- gagne : OK.
- perdu : OK.
- archive : OK.
- opposition : OK.
- fiche supprimée avant échéance : OK.
- budget négatif refusé sans création : OK.
- reprise identifiant stable sans nouvelle fiche : OK.
- panne-smtp puis reprise ciblée : OK.
- panne-odoo puis reprise ciblée : OK.

## Mesure du temps humain

**Non mesurée.** Les données brutes attendent le chronométrage d’un opérateur. Aucun gain réel ni pourcentage n’est annoncé à partir de l’exemple du PDF.

## Limites

SMTP local : réception en capture prouvée, délivrabilité externe non évaluée. Pas de garantie SMTP exactement une fois en cas de panne entre acceptation et confirmation dans Odoo. Les reprises concurrentes d’une même demande sont à éviter. Les résultats sur cinq profils ne constituent pas une mesure de performance à grande échelle.
