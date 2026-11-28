# Mesure du temps gagné

**Statut : non mesuré.** Aucun pourcentage observé n’est encore revendiqué.

Le jeu à comparer est celui des cinq leads dans `tests/leads_test.csv`. Sara est prise en charge dans les deux modes ; quatre relances sont donc à traiter dans les deux modes.

1. Ouvrir `evidence/mesures_temps.csv` et chronométrer les opérations humaines actives.
2. Pour le mode manuel : saisir la demande dans Odoo, calculer et enregistrer le score, envoyer la bienvenue et la notification, puis vérifier et effectuer la relance conditionnelle.
3. Pour le mode automatisé : mesurer la supervision habituelle, la prise en charge et les corrections réellement nécessaires. Exclure le remplissage du formulaire client des deux modes.
4. Ne compter ni les trois jours d’attente ni les temps machine. Mesurer l’exécution de la relance dans les deux modes ; sa seule planification n’est pas équivalente.
5. Séparer l’installation, le développement et la préparation des captures du traitement courant.
6. Exécuter `python scripts/measure.py` pour produire le calcul depuis les lignes renseignées.

| Indicateur | Résultat observé |
|---|---|
| Travail humain manuel total | Non mesuré |
| Travail humain avec n8n | Non mesuré |
| Gain en minutes | Non mesuré |
| Réduction de l’effort humain | Non mesurée |

Les 40 minutes, 2,5 minutes et 93,75 % du PDF sont exclusivement un exemple. Ne pas les recopier comme résultats.
