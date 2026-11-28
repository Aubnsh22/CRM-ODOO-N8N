# Décisions techniques

Référence fonctionnelle : `Projet_Automatisation_Parcours_Client_n8n_Odoo.pdf`, pages 1 à 7, et `PLAN_PROJET_N8N_ODOO.md`.

## Choix

- Odoo Community 18, module CRM et module local SmartDigital. Le node Odoo v1 de n8n est explicitement utilisé pour l’API RPC d’Odoo 18. La version v2 du node cible une autre génération d’API ; ne pas la substituer sans validation.
- n8n 2.43.7, image déjà disponible, épinglée par digest. SQLite est conservé dans un volume persistant ; la clé de chiffrement est générée dans `.env`.
- PostgreSQL 16 pour Odoo ; l’image réellement utilisée sera consignée dans les preuves d’environnement.
- Mailpit 1.27.4 : capture SMTP locale, sans routage Internet. Cette démonstration vérifie les messages acceptés en SMTP, pas la délivrabilité externe.
- Score déterministe JavaScript. Application mobile ne vaut pas les 20 points développement, conformément à la page 6 du PDF. L’entreprise de Youssef est vide.
- La case « Pris en charge » est la décision métier explicite qui bloque la relance. L’affectation à un commercial seule ne la bloque pas.
- Une fiche archivée/perdue, gagnée (probabilité 100), opposée au contact ou déjà relancée n’est pas relancée. Une probabilité de 0 n’indique pas à elle seule une perte : un lead neuf peut avoir cette valeur.
- Les messages sont en texte brut : les champs saisis ne peuvent pas injecter de HTML.
- Le formulaire de production du workflow de démonstration est utilisé pour cinq soumissions consécutives. L’URL de test requiert un mode d’écoute et ne doit pas servir de lien permanent.

## Références consultées le 27 novembre 2026

- [Installation Docker n8n](https://docs.n8n.io/hosting/installation/docker/) : persistance, clé de chiffrement, SQLite et PostgreSQL. La page signale sa migration vers la documentation Compose.
- [Wait n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.wait/) : attente persistante avant reprise. La copie de démonstration utilise une minute ; le final trois jours, pas trois jours ouvrés.
- [API externe Odoo 18](https://www.odoo.com/documentation/18.0/developer/reference/external_api.html) : authentification, lecture, création et mise à jour de modèles.
- [Mailpit Docker](https://mailpit.axllent.org/docs/install/docker/) : SMTP et interface de capture.
- Le code embarqué dans l’image n8n 2.43.7 a été lu pour vérifier les paramètres effectifs du node Odoo v1 et ses réponses `{id: ...}`.

## Limites à présenter

Une contrainte SQL unique protège la création CRM. Les marqueurs d’envoi évitent les rejeux séquentiels déjà confirmés. Ils ne garantissent pas une livraison SMTP « exactement une fois » dans une fenêtre de panne entre acceptation et sauvegarde, ou lors de reprises concurrentes. Contrôler Mailpit et reprendre le node en échec avant de rejouer ; ne pas lancer deux reprises de la même exécution en parallèle.

La mesure du travail humain nécessite un opérateur et un chronométrage réel. Les durées de développement ou d’exécution des scripts ne constituent pas cette mesure.
