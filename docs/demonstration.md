# Démonstration de bout en bout

## Préparation

Ouvrir le formulaire de démonstration, Odoo, n8n et Mailpit. Vérifier qu’un seul des deux workflows de remise est publié. Conserver une minute d’attente dans la copie de démonstration et trois jours dans le final.

## Présentation

1. Montrer les six champs du formulaire et soumettre les cinq profils du CSV. Le lot de preuve initial existe déjà ; ne pas le rejouer sans distinguer les nouvelles demandes.
2. Ouvrir Sara dans Odoo et cocher **Pris en charge** avant l’expiration de sa minute. Cette action a été effectuée automatiquement via l’API pendant la recette initiale ; une présentation peut la faire manuellement dans le CRM.
3. Dans CRM, ouvrir **Démo - 5 leads** : la vue dédiée affiche les cinq fiches, scores et dates de relance sans les données des tests complémentaires. Montrer aussi l’onglet **Parcours SmartDigital** d’une fiche : Ahmed 100/Chaud, Sara 70/Chaud, Youssef 30/Froid, Salma 30/Froid et Omar 80/Chaud.
4. Afficher dans Mailpit les cinq bienvenues personnalisées et les cinq notifications commerciales.
5. À l’échéance, vérifier les quatre relances et l’absence de relance pour Sara. Montrer dans son exécution la branche **Fin sans relance**, raison **Pris en charge**.
6. Montrer que le workflow final conserve trois jours, puis présenter le schéma et les exports JSON.
7. Présenter la méthode de mesure du travail humain. Si les chronométrages ne sont pas renseignés, annoncer « non mesuré » et expliquer le protocole à compléter.

## Preuves

- `evidence/captures/formulaire_ahmed.png` : formulaire rempli avant soumission.
- `evidence/captures/soumission_*.png` : réception des quatre autres formulaires.
- `evidence/captures/odoo_cinq_leads.png` : les cinq fiches, scores, prise en charge et relances.
- `evidence/captures/workflow_n8n.png` et `executions_n8n.png` : graphe et exécution réelle.
- `evidence/captures/bienvenue_ahmed.png` et `emails_ahmed.png` : réception SMTP et personnalisation.
- `evidence/resultats_demo.json` : lecture des fiches, messages et exécutions réelles.
- `evidence/prise_en_charge_sara.json` : identifiant et instant de prise en charge.
- `evidence/persistence_avant.json` et `persistence_apres.json` : test séparé de redémarrage.
- Voir `rapport_tests.md` pour les résultats vérifiés et les éventuels contrôles non exécutés.

Les messages et fiches « Test … » concernent des vérifications complémentaires. Les exclure du comptage du lot principal.
