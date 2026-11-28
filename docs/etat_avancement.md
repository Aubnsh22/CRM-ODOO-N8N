# État d’avancement

Projet exécuté localement le 27 novembre 2026 selon `PLAN_PROJET_N8N_ODOO.md`.

| Phase du plan | État et preuve |
|---|---|
| 1. Environnement | Réalisé : Docker Compose, volumes et images épinglées ; services locaux fonctionnels |
| 2. Formulaire | Réalisé : Form Trigger avec six champs, validation et normalisation |
| 3. CRM | Réalisé : module Community, leads réels, identifiant stable et contrainte unique |
| 4. Scoring | Réalisé : cinq résultats exacts et tests des seuils |
| 5. Messages | Réalisé : bienvenues et notifications capturées dans Mailpit |
| 6. Relance | Réalisé : J+3 dans le final, une minute dans la démo, statut relu et exclusion de Sara |
| 7. Recette | Réalisé : cinq exécutions réussies, quatorze messages du lot principal, captures et tests complémentaires |
| 8. Temps gagné | **À compléter avec un opérateur** : protocole, fichier de saisie et calcul fournis, valeurs non mesurées |
| 9. Remise | Exports issus de n8n, schéma Mermaid/SVG, documentation et preuves fournis |

## État laissé sur la machine

Le workflow de démonstration à une minute est publié. La version finale à trois jours est importée et reste inactive pour ne pas lancer de relances longues par inadvertance. Les workflows isolés de validation sont désactivés. Les services restent disponibles pour la présentation.

Les cinq leads principaux sont accessibles dans **CRM → Démo - 5 leads**. Les fiches supplémentaires « Test … » appartiennent à la recette de robustesse ; certaines sont archivées et une fiche créée exprès a été supprimée pour vérifier la branche « fiche absente ».

## Travail restant

Un opérateur doit mesurer son travail humain manuel et automatisé selon `docs/mesure_temps.md`, renseigner `evidence/mesures_temps.csv`, puis lancer `python scripts/measure.py`. Le projet ne revendique pas le pourcentage d’exemple du PDF.

Le délai de 72 heures n’a pas été observé en temps réel : la logique est démontrée à une minute et la reprise après redémarrage à deux minutes. Cette distinction est conservée dans le rapport.
