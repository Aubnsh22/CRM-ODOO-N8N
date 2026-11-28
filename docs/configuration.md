# Configuration

## Versions et réseau

Odoo 18.0, n8n 2.43.7, PostgreSQL 16 et Mailpit 1.27.4. Voir `compose.yaml` pour les images et `evidence/` pour les vérifications effectivement réalisées.

Les interfaces sont liées à `127.0.0.1`. Entre conteneurs, utiliser les noms DNS Compose : `odoo`, `db`, `mailpit`. Les URL `localhost` servent au navigateur de l’utilisateur, pas à la communication entre services.

## Credentials n8n

| Type | Nom | Paramètres |
|---|---|---|
| Odoo API | SmartDigital Odoo | URL `http://odoo:8069`, base `smartdigital`, utilisateur `n8n@smartdigital.test`, secret local de `.env` |
| SMTP | SmartDigital SMTP local | Hôte `mailpit`, port `1025`, SSL/TLS désactivé, STARTTLS désactivé, sans utilisateur ni mot de passe |

Les scripts importent ces credentials dans le gestionnaire n8n. Le fichier intermédiaire `.local/credentials.json` contient des secrets : il est ignoré par Git et exclu des livrables.

## Champs Odoo

Le module SmartDigital ajoute à `crm.lead` les champs préfixés `sd_` : identifiant unique de soumission, service, budget, urgence, source, date, score, catégorie, détail de qualification, prise en charge, opposition au contact et dates des trois envois. L’onglet **Parcours SmartDigital** expose ces informations.

La contrainte `unique(sd_submission_id)` est complétée par un verrou transactionnel PostgreSQL. Le node de création retrouve la fiche lors d’une reprise du même identifiant. L’identifiant contient l’horodatage original du formulaire et l’e-mail normalisé, et reste stable lors d’une reprise de la même entrée.

L’utilisateur technique dispose des droits CRM sur les leads ; il n’est pas administrateur des paramètres. Le compte administrateur sert à l’installation et à la démonstration.

## Reprises

La notification est une branche indépendante ; son erreur est dirigée vers un node explicite de reprise. Sa date n’est enregistrée qu’après succès. La bienvenue et sa confirmation précèdent l’attente. Une bienvenue déjà confirmée est sautée lors d’une reprise, et la relance est relue/contrôlée à échéance.

En cas d’échec, examiner le node concerné et Mailpit avant de reprendre. Les dates évitent les rejeux séquentiels confirmés ; ne pas démarrer des reprises concurrentes. Un état SMTP ambigu demande une vérification manuelle.

La reprise n8n peut repartir du node en échec sans rejouer l’autre branche. Après une panne SMTP globale, vérifier séparément `sd_notification_at`. Si la notification manque et qu’aucun message ambigu n’a été accepté, exécuter `python scripts/retry_notification.py --lead-id ID`. Ce script envoie uniquement la notification interne vers Mailpit et la confirme dans Odoo ; une seconde invocation ne renvoie rien. Le serveur SMTP reste strictement local. Si Odoo a redémarré, attendre sa disponibilité avant de reprendre une exécution en erreur.

## Conservation et secrets

Ne pas exporter `.env`, `.local`, le volume n8n ou ses journaux de configuration. Les captures de démonstration doivent montrer uniquement des données fictives. Les exports livrés conservent les références aux credentials, sans leurs valeurs.
