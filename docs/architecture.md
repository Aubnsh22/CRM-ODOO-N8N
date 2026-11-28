# Architecture et logique

Le Form Trigger reçoit la demande. Le node Code valide les champs et construit un identifiant stable à partir de l’horodatage de soumission et de l’e-mail. Odoo crée ou retrouve un `crm.lead` avec `type=lead`.

Un second node Code calcule le score puis Odoo enregistre score, catégorie, priorité et enrichissement. Une lecture fournit les informations courantes aux deux branches de communication. La notification interne et la bienvenue utilisent SMTP ; chacune conserve sa propre date de succès dans Odoo.

Après la bienvenue, Wait suspend le parcours. À échéance, le workflow relit la fiche dans le CRM. Une fiche active, non traitée, non gagnée, sans opposition, avec bienvenue confirmée et sans relance confirmée reçoit le suivi. Sinon la branche de fin explique l’arrêt dans les données d’exécution. Une fiche perdue/archivée est inactive ; une fiche supprimée produit une sortie vide contrôlée. Une erreur de lecture Odoo arrête l’envoi.

Le schéma lisible est `parcours_client.svg`, sa source est `parcours_client.mmd`. Les branches sont indépendantes dans le graphe mais n8n peut les exécuter séquentiellement. L’ordre ne constitue pas une garantie de parallélisme.

Le workflow final attend trois jours écoulés selon Wait, pas trois jours ouvrés. La copie de démonstration attend une minute. Un test distinct à deux minutes sert à vérifier la persistance, car n8n n’enregistre pas une attente de moins de 65 secondes de la même manière.
