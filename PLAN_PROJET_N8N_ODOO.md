# Plan d’exécution pour agent IA — Automatisation du parcours client avec n8n et Odoo

## 1. Mission et référence

Construire, tester et documenter pour l’entreprise fictive **SmartDigital** un parcours complet :

**Formulaire web → création d’un lead Odoo → enrichissement et scoring → bienvenue personnalisée et notification commerciale → attente J+3 → relecture Odoo → relance uniquement si le lead reste non traité.**

Ce plan reprend le document fourni `Projet_Automatisation_Parcours_Client_n8n_Odoo.pdf` (7 pages). Le PDF constitue la référence fonctionnelle ; les choix complémentaires de ce plan servent à rendre l’implémentation reproductible et vérifiable.

**Instruction à l’agent chargé de la réalisation :** exécuter les phases ci-dessous et produire les livrables, pas seulement une proposition. Inspecter d’abord le dossier et les éventuelles instructions `AGENTS.md`. Conserver les fichiers existants. Documenter les décisions, les commandes réellement utilisées, les versions retenues et les blocages. Ne pas déclarer un test réussi sans preuve observée. Si des identifiants manquent, continuer les tâches indépendantes et préciser ce qui reste à connecter.

Le présent fichier est un plan : il ne signifie pas que l’environnement, les workflows ou les tests ont déjà été réalisés.

## 2. Périmètre et décisions par défaut

| Élément | Décision de réalisation |
|---|---|
| Langue | Français pour le formulaire, les messages et la documentation |
| Entreprise | SmartDigital, prestataire de services numériques |
| Déploiement | Local avec Docker Compose, sauf environnement existant adapté |
| Orchestration | n8n, avec stockage persistant des workflows, identifiants et exécutions en attente |
| CRM | Odoo Community auto-hébergé, module CRM et fonctionnalité leads activés |
| Base de données | PostgreSQL pour Odoo ; stockage n8n supporté par la version retenue |
| E-mails | SMTP de test ; privilégier un serveur de capture local tel que Mailpit pour une démonstration sans envoi externe |
| Formulaire | Form Trigger de n8n, sans application web séparée sauf nécessité technique |
| Enrichissement | Données dérivées du formulaire, sans recherche externe ni service payant |
| Scoring | Règles JavaScript déterministes, sans modèle IA |
| Délai final | 3 jours ; copie distincte de démonstration à 1 minute |
| Devise | MAD / DH |
| Temps | Horodatages stockés en UTC ; affichage documenté en Africa/Casablanca |

Avant de fixer les images Docker, consulter les documentations officielles actuelles de n8n, Odoo et du serveur SMTP choisi. Vérifier la compatibilité des versions, de PostgreSQL, des opérations du node Odoo et de l’authentification. Épingler les versions effectivement testées ; ne pas utiliser implicitement `latest`. Consigner les liens et dates de consultation dans `docs/decisions.md`.

Un serveur de capture prouve la génération et la réception SMTP locales, pas la délivrabilité sur Internet. Pour une démonstration externe demandée ultérieurement, utiliser exclusivement des boîtes contrôlées par l’équipe.

## 3. Livrables attendus

```text
.
├── PLAN_PROJET_N8N_ODOO.md
├── README.md
├── compose.yaml
├── .env.example
├── .gitignore
├── workflows/
│   ├── workflow_n8n_odoo.json
│   └── workflow_n8n_odoo_demo.json
├── odoo/
│   └── [configuration ou module minimal, uniquement si nécessaire]
├── scripts/
│   ├── [script de préparation des données de démonstration]
│   └── [vérifications reproductibles du scoring et des résultats]
├── tests/
│   └── leads_test.csv
├── docs/
│   ├── architecture.md
│   ├── parcours_client.mmd
│   ├── parcours_client.svg
│   ├── configuration.md
│   ├── decisions.md
│   ├── demonstration.md
│   ├── rapport_tests.md
│   └── mesure_temps.md
└── evidence/
    ├── captures/
    └── mesures_temps.csv
```

Les éléments entre crochets décrivent des fichiers à nommer selon l’implémentation. Le minimum demandé par le sujet reste : export JSON, schéma lisible, démonstration de cinq leads et mesure du temps gagné. Les autres fichiers permettent à un évaluateur de reproduire le résultat.

## 4. Architecture et parcours

```mermaid
flowchart TD
    A[Formulaire n8n] --> B[Valider et normaliser]
    B --> C[Créer ou retrouver le lead Odoo]
    C --> D[Enrichir et calculer le score]
    D --> E[Enregistrer score et catégorie dans Odoo]
    E --> F[Bienvenue personnalisée]
    E --> G[Notification commerciale]
    F --> H[Attente persistante J+3]
    H --> I[Relire le lead dans Odoo]
    I --> J{Toujours ouvert et non traité ?}
    J -->|Oui, relance non envoyée| K[Relance personnalisée]
    K --> L[Enregistrer la date de relance]
    J -->|Non| M[Arrêt sans relance]
    B -->|Données invalides| N[Erreur explicite, aucune création]
```

Les messages de bienvenue et de notification sont deux actions indépendantes après qualification. Deux branches n8n n’impliquent pas nécessairement une exécution simultanée : vérifier le comportement de la version retenue. Une défaillance de notification interne ne doit pas produire une seconde bienvenue ou annuler silencieusement le suivi client. Adapter les branches et la gestion d’erreurs pour respecter ce comportement.

## 5. Phase 1 — Préparer et valider l’environnement

1. Inventorier le dossier, les outils installés, Docker et les ports disponibles.
2. Créer la configuration Compose : Odoo, sa base PostgreSQL, n8n et SMTP de capture. Ajouter les volumes persistants et des contrôles de disponibilité adaptés.
3. Distinguer les URL internes entre conteneurs des URL accessibles dans le navigateur. Dans n8n, `localhost` désigne son propre conteneur, pas Odoo.
4. Fournir `.env.example` avec des valeurs factices et la description de chaque variable. Garder les secrets réels hors du dépôt et des exports ; conserver durablement la clé de chiffrement n8n.
5. Initialiser Odoo, installer CRM, activer les leads et créer un utilisateur technique avec les droits nécessaires.
6. Configurer les identifiants Odoo et SMTP dans le gestionnaire de credentials n8n. Vérifier les capacités du node installé ; employer une opération personnalisée ou une API officielle compatible si nécessaire.
7. Vérifier séparément la connexion à Odoo, la création/lecture d’une fiche de test et la réception d’un message dans le serveur SMTP local.
8. Documenter démarrage, arrêt, accès aux interfaces, import du workflow et association des credentials.

**Critère de passage :** n8n communique réellement avec Odoo et le SMTP ; un redémarrage conserve les données. Ne pas construire tout le scénario avant d’avoir validé ces connexions.

## 6. Phase 2 — Formulaire et contrat de données

Créer les champs suivants dans Form Trigger :

| Champ | Type et validation | Exemple |
|---|---|---|
| Nom complet | Texte obligatoire, espaces superflus supprimés | Ahmed Benali |
| E-mail | Adresse obligatoire, validation syntaxique | ahmed@example.test |
| Entreprise | Texte facultatif ; vide signifie non renseignée | TechSolutions |
| Service demandé | Liste : IA, Développement web, Application mobile, Conseil | IA |
| Budget estimé | Nombre positif ou nul, en DH ; obligatoire | 15000 |
| Urgence | Liste : Urgent, Normal ; obligatoire | Urgent |

Normaliser les réponses dans un objet stable :

```json
{
  "submission_id": "identifiant-stable-de-la-soumission",
  "received_at": "horodatage-UTC-ISO-8601",
  "full_name": "Ahmed Benali",
  "email": "ahmed@example.test",
  "company": "TechSolutions",
  "service": "IA",
  "budget_mad": 15000,
  "urgent": true,
  "source": "formulaire web"
}
```

- Valider également dans le workflow, même si le formulaire effectue déjà des contrôles.
- Ne pas interpréter une valeur invalide comme un budget nul ; rejeter explicitement les entrées invalides.
- Attribuer un identifiant de soumission avant la création CRM et le conserver lors des reprises.
- Distinguer une reprise technique d’une nouvelle demande du même client : l’adresse e-mail seule n’est pas une clé unique de demande.
- Vérifier le comportement des URL de test et de production du formulaire dans la version retenue, puis le documenter. Pour cinq soumissions consécutives, utiliser le mode qui reste réellement disponible.

**Critère de passage :** chaque soumission valide fournit un objet normalisé ; une saisie invalide ne crée pas de lead.

## 7. Phase 3 — Création et mise à jour dans Odoo

Créer un véritable enregistrement `crm.lead` avec `type = lead`, puis conserver son identifiant pour toutes les étapes suivantes.

| Donnée | Destination envisagée |
|---|---|
| Nom et service | `name` : « Ahmed Benali - IA » |
| Nom du contact | `contact_name` |
| E-mail | `email_from` |
| Entreprise | `partner_name` |
| Nature de la fiche | `type = lead` |
| Budget, service, urgence, source, date | Champs dédiés ou description structurée |
| Score et catégorie | Champs dédiés de préférence ; tags/description possibles si documentés |
| Identifiant de soumission | Champ stable exploitable pour la déduplication |
| État de prise en charge | Champ explicite ou étapes CRM précisément définies |
| Dates d’envoi | État persistant des messages de bienvenue, notification et relance |

Inspecter les champs réellement disponibles avant de construire les requêtes. Les noms de champs personnalisés devront être créés et documentés ; ne pas supposer leur existence. Si nécessaire, fournir un petit module Odoo Community pour les champs de suivi, sans dépendance implicite à Odoo Studio.

Définir des états métier sans ambiguïté : `Nouveau / Non traité`, `Pris en charge`, `Gagné`, `Perdu`. Être affecté à un commercial ne suffit pas automatiquement à signifier « traité » ; définir une action explicite de prise en charge.

Avant une reprise de création, rechercher l’identifiant de soumission. Le retrouver doit permettre de continuer sur la fiche existante. Une simple recherche puis création ne garantit pas l’absence de doublons en concurrence : utiliser une contrainte unique ou documenter et tester une stratégie de sérialisation adaptée au périmètre.

**Critère de passage :** une demande crée une seule fiche, ses données sont visibles, et une reprise réutilise son identifiant.

## 8. Phase 4 — Enrichissement et scoring conformes au PDF

Ajouter la provenance, la date de réception, une catégorie de budget (`≥ 10 000 DH` ou `< 10 000 DH`), la famille du service, l’urgence, les composantes du score et la catégorie commerciale.

| Critère | Points |
|---|---:|
| Budget ≥ 10 000 DH | 40 |
| Projet urgent | 30 |
| Service IA ou Développement web | 20 |
| Entreprise renseignée après normalisation | 10 |

| Score | Catégorie |
|---|---|
| 70 à 100 inclus | Chaud |
| 40 à 69 inclus | Tiède |
| 0 à 39 inclus | Froid |

**Arbitrage explicite du document :** l’exemple narratif évoque une application mobile comme du développement, mais la page 6 classe expressément l’application mobile parmi les autres services pour le test de Youssef. Pour obtenir les cinq scores de référence, attribuer les 20 points uniquement à `IA` et `Développement web`. Garder `Application mobile` à 0 point sur ce critère et expliquer ce choix dans la documentation.

Implémenter une fonction JavaScript pure, testable, à partir des données normalisées :

```javascript
function scoreLead(lead) {
  const breakdown = {
    budget: lead.budget_mad >= 10000 ? 40 : 0,
    urgency: lead.urgent === true ? 30 : 0,
    service: ["IA", "Développement web"].includes(lead.service) ? 20 : 0,
    company: lead.company.trim().length > 0 ? 10 : 0
  };
  const score = Object.values(breakdown).reduce((sum, n) => sum + n, 0);
  const category = score >= 70 ? "Chaud" : score >= 40 ? "Tiède" : "Froid";
  return { score, category, breakdown };
}
```

Le contrat de normalisation garantit ici un budget numérique et une entreprise de type chaîne, éventuellement vide. Adapter l’enveloppe d’entrée/sortie au node Code de la version n8n utilisée. Sauvegarder les résultats dans Odoo avant les envois. Vérifier séparément les valeurs de priorité acceptées par Odoo ; ne pas écrire arbitrairement « Chaud » dans un champ technique incompatible.

**Critère de passage :** les scores correspondent exactement au tableau de la section 11 et restent consultables dans le CRM.

## 9. Phase 5 — Bienvenue et notification commerciale

### Message client

- Objet : `Bienvenue chez SmartDigital !`
- Corps : salutation nominative, confirmation du service demandé, annonce d’un prochain contact et signature SmartDigital.
- Exemple : « Bonjour Ahmed Benali, nous avons bien reçu votre demande concernant notre service IA. Notre équipe vous contactera prochainement pour discuter de votre projet. Cordialement, l’équipe SmartDigital. »

### Notification interne

- Destinataire configurable : boîte commerciale de test.
- Objet : `[Chaud] Nouveau lead SmartDigital — Ahmed Benali` ; adapter la catégorie à chaque lead.
- Corps : nom, entreprise, e-mail, service, budget, urgence, détail du score, catégorie et lien navigateur vers la fiche Odoo.

### Contraintes d’implémentation

- Ne pas exposer le score interne dans l’e-mail client.
- Échapper les valeurs du formulaire dans les messages HTML ; fournir une version texte si possible.
- Conserver explicitement les données utiles et `lead_id` entre les nodes : une réponse SMTP ou Odoo peut remplacer l’objet courant.
- Enregistrer le résultat de chaque action et distinguer message accepté par SMTP et livraison externe.
- Prévoir des reprises ciblées, sans rejouer automatiquement les autres messages déjà envoyés.
- En cas d’issue SMTP ambiguë, contrôler la boîte de capture avant une reprise : un indicateur enregistré après envoi ne garantit pas à lui seul un envoi exactement une fois.

**Critère de passage :** cinq bienvenues personnalisées et cinq notifications sont présentes dans la boîte de test, reliées aux cinq leads.

## 10. Phase 6 — Relance conditionnelle à J+3

1. Après la bienvenue, programmer l’attente avec le node Wait à **3 Days** dans le workflow final.
2. À la reprise, relire le lead dans Odoo par son identifiant ; ne pas réutiliser son ancien statut.
3. Envoyer une relance seulement si la fiche existe, reste active et non traitée, n’est ni gagnée ni perdue et n’a pas déjà reçu cette relance.
4. Respecter aussi une éventuelle opposition au contact si cette information est gérée dans le projet.
5. Si la lecture du CRM échoue, ne pas envoyer sur la base d’un statut ancien : enregistrer l’erreur et prévoir une reprise.
6. Si la fiche a été supprimée ou archivée, terminer sans message et conserver la raison.
7. Envoyer un suivi personnalisé rappelant le service demandé, puis enregistrer la date et le résultat.

Créer `workflow_n8n_odoo_demo.json` avec une attente de **1 minute**. Les deux exports doivent partager la même logique métier, les différences étant limitées aux paramètres de démonstration documentés. Activer uniquement celui destiné au test pour éviter les parcours concurrents involontaires.

Le délai correspond au paramètre de trois jours de Wait ; vérifier et documenter sa sémantique dans la version retenue. Ne pas ajouter trois jours ouvrés sans demande explicite.

**Critère de passage :** un lead non traité reçoit la relance et un lead pris en charge pendant l’attente ne la reçoit pas. Un redémarrage n’efface pas l’exécution en attente ; une indisponibilité peut retarder l’envoi et doit être signalée.

## 11. Phase 7 — Jeu de cinq leads et recette

Créer `tests/leads_test.csv` avec ces données exactes. Les adresses ci-dessous sont réservées au serveur SMTP de capture local ; les remplacer par des adresses contrôlées en cas d’envoi externe.

| Nom | Entreprise | E-mail local | Service | Budget DH | Urgence | Score attendu | Catégorie |
|---|---|---|---|---:|---|---:|---|
| Ahmed | TechSolutions | ahmed@example.test | IA | 15000 | Urgent | 100 | Chaud |
| Sara | WebPro | sara@example.test | Développement web | 12000 | Normal | 70 | Chaud |
| Youssef | **champ vide** | youssef@example.test | Application mobile | 6000 | Urgent | 30 | Froid |
| Salma | DataCorp | salma@example.test | IA | 8000 | Normal | 30 | Froid |
| Omar | BusinessTech | omar@example.test | Conseil | 20000 | Urgent | 80 | Chaud |

Pour Youssef, « indépendant » décrit son profil mais ne doit pas être saisi comme entreprise, sinon il obtiendrait 10 points supplémentaires.

### Démonstration principale

1. Démarrer les services et montrer le workflow de démonstration ainsi que sa configuration à 1 minute.
2. Soumettre les cinq demandes au moyen du formulaire réel ; éviter de remplacer cette preuve par cinq créations directes via API.
3. Pour Sara, passer la fiche à `Pris en charge` immédiatement après sa création, avant l’expiration de sa minute d’attente. Soumettre cette demande séparément si cela facilite la manipulation.
4. Afficher les cinq exécutions et les cinq fiches CRM, leurs champs, leurs scores et leurs catégories.
5. Montrer les cinq bienvenues et les cinq notifications internes.
6. Après échéance, vérifier quatre relances pour Ahmed, Youssef, Salma et Omar, et aucune pour Sara.
7. Vérifier la fin de la branche de Sara avec une raison explicite d’absence de relance.
8. Montrer séparément l’export final configuré à trois jours. Présenter le test à une minute comme une simulation du délai, pas comme une observation de 72 heures.

Pour ce scénario sans incident ni rejeu : **5 leads, 5 bienvenues, 5 notifications, 4 relances**, soit 14 messages dans le serveur de capture. Adapter le comptage si les messages de préparation sont présents, en filtrant par lot de test.

### Vérifications complémentaires utiles

- Budget exactement égal à 10 000 DH : attribution des 40 points.
- Catégorie Tiède : cas isolé avec 40 ou 60 points ; le jeu imposé ne contient aucun lead tiède.
- Seuils de classification 39/40 et 69/70 : tests unitaires de la fonction de classification.
- Champs invalides, entreprise vide ou composée d’espaces, urgence normale.
- Reprise d’une soumission identique : pas de nouvelle fiche ni de renvoi déjà confirmé.
- Odoo indisponible : erreur visible et aucun envoi fondé sur des données non enregistrées.
- SMTP indisponible : erreur identifiable et reprise ciblée.
- Lead gagné, perdu, archivé ou absent à l’échéance : pas de relance.
- Redémarrage n8n pendant une attente de démonstration : reprise après disponibilité.
- Import des JSON dans une instance de validation ou un espace isolé, association des credentials puis essai complet.

Garder les cas additionnels séparés des cinq leads de remise. Pour chaque test, enregistrer : données, résultat attendu, résultat observé, identifiant de lead, identifiant d’exécution, horodatage et preuve. Ne pas effacer une base existante pour remettre la démonstration à zéro.

## 12. Phase 8 — Mesurer le temps gagné

Comparer **le temps de travail humain actif** sur les mêmes cinq profils et le même périmètre de tâches. Ne compter ni les trois jours d’attente ni le temps d’exécution machine comme du travail humain.

### Protocole

1. Définir le début de mesure : une demande complète est disponible. Exclure le temps passé par le client à remplir le formulaire dans les deux modes.
2. Pour chaque lead, chronométrer le traitement manuel : saisie CRM, qualification/scoring, bienvenue, notification et préparation/exécution conditionnelle de la relance.
3. Rejouer le même scénario avec n8n, dans un lot distinct, et chronométrer uniquement les actions humaines résiduelles : supervision normale, vérification utile, prise en charge et correction éventuelle.
4. Comparer une relance exécutée avec une relance exécutée : si le manuel ne mesure que sa planification, isoler ce poste et ne pas annoncer un gain sur le cycle complet.
5. Consigner à part la configuration initiale, le développement, les captures et la présentation académique. Ne pas les mélanger au coût de traitement courant.
6. Utiliser un chronomètre et enregistrer les durées brutes. Si un opérateur humain est nécessaire pour le protocole manuel, lui fournir les consignes et marquer les mesures comme en attente tant qu’elles ne sont pas réalisées.

Structure de `evidence/mesures_temps.csv` :

```csv
lead,mode,tache,duree_secondes,date,operateur,notes
```

Calculs à effectuer à partir des valeurs observées :

```text
T_manuel = somme des secondes de travail humain en mode manuel
T_auto = somme des secondes de travail humain en mode automatisé
Gain_secondes = T_manuel - T_auto
Gain_pourcentage = 100 × Gain_secondes / T_manuel, si T_manuel > 0
Gain_moyen_par_lead = Gain_secondes / 5
```

Le PDF illustre 40 minutes contre 2,5 minutes, soit 37,5 minutes et 93,75 % de gain. **Ces chiffres sont des exemples, pas des résultats du projet.** Les remplacer par des mesures réelles ou laisser le résultat clairement indiqué « non mesuré ». Documenter les limites d’un échantillon de cinq leads et toute extrapolation.

**Critère de passage :** le rapport permet de recalculer les résultats depuis les durées brutes et distingue explicitement mesure, estimation et exemple.

## 13. Phase 9 — Documentation, export et remise

1. Exporter les workflows depuis l’instance n8n fonctionnelle, puis contrôler la validité JSON, les connexions et les paramètres.
2. Inspecter les exports : retirer secrets, mots de passe, clés, données d’exécution épinglées et informations personnelles inutiles. Documenter les credentials à recréer et les références à réassocier.
3. Vérifier que l’export final contient l’attente à trois jours et que seul l’export de démonstration utilise une minute.
4. Fournir le schéma en source Mermaid et dans un format directement lisible, tel que SVG ; aligner les branches et conditions sur le workflow livré.
5. Écrire un README avec prérequis, versions, démarrage, préparation Odoo, création des credentials, import, activation, URL du formulaire, démonstration et dépannage courant.
6. Rédiger un déroulé de démonstration court : formulaire → cinq fiches → scores → messages → relance/absence de relance → temps gagné.
7. Conserver des captures lisibles avec noms stables, sans secrets. Associer les preuves aux tests dans le rapport.
8. Fournir une synthèse finale : fichiers livrés, tests réellement exécutés, résultats, commandes de reproduction et limites restantes.

## 14. Ordre de réalisation et points de contrôle

| Phase | Résultat vérifiable avant de poursuivre |
|---|---|
| 1. Environnement | Odoo et SMTP accessibles depuis n8n, données persistantes |
| 2–3. Parcours minimal | Une soumission réelle crée un lead Odoo avec les bons champs |
| 4. Qualification | Score et catégorie exacts, enregistrés dans le CRM |
| 5. Communications | Bienvenue personnalisée et notification effectivement reçues |
| 6. Relance | Branche d’envoi et branche d’arrêt démontrées après relecture Odoo |
| 7. Recette | Cinq profils conformes, résultats observés et preuves sauvegardées |
| 8. Mesure | Durées réelles, comparaison cohérente et calcul reproductible |
| 9. Remise | JSON importables, diagramme, documentation et preuves complets |

Réaliser d’abord le parcours minimal, puis ajouter chaque capacité. Garder l’interface sobre ; consacrer l’effort à la fiabilité du scénario, à sa compréhension et aux preuves demandées.

## 15. Définition de terminé

- [ ] L’environnement peut être relancé à partir des fichiers et des consignes livrés.
- [ ] Le formulaire réel déclenche le workflow et refuse les données invalides.
- [ ] Les cinq demandes créent cinq véritables leads Odoo.
- [ ] Les scores sont exactement **100, 70, 30, 30, 80** et les catégories conformes.
- [ ] L’enrichissement et le score sont sauvegardés dans Odoo.
- [ ] Chaque lead reçoit une bienvenue personnalisée et une notification commerciale correspondante existe.
- [ ] L’export final attend trois jours ; la copie de démonstration attend une minute.
- [ ] Le statut est relu à l’échéance et la prise en charge empêche la relance.
- [ ] Le scénario principal montre quatre relances et aucune relance pour Sara prise en charge.
- [ ] Les reprises, les erreurs principales et la persistance de l’attente ont été vérifiées.
- [ ] Le JSON exporté est importable et ne contient aucun secret.
- [ ] Le schéma correspond au fonctionnement livré.
- [ ] La démonstration de cinq leads est appuyée par des preuves consultables.
- [ ] Le gain de temps repose sur des mesures réelles, avec méthode et données brutes.
- [ ] Les éventuelles limites sont explicites ; aucune preuve ou mesure n’est inventée.
