# Skill Jira Todo Fetcher (Python)

Ce skill permet de récupérer automatiquement les tâches "à faire" depuis votre projet Jira.

## Installation

Aucune installation requise - le skill utilise uniquement la bibliothèque standard Python.

## Configuration

Créez un fichier `.env` dans le répertoire `scripts/` avec vos identifiants :

```env
JIRA_EMAIL=votre.email@exemple.com
JIRA_API_TOKEN=votre_token_api
```

## Utilisation

### Afficher les tâches "To Do"

```bash
python3 ./scripts/index.py
```

### Afficher les tâches ET télécharger les pièces jointes

```bash
python3 ./scripts/index.py --download-attachments
```

## Fonctionnalités

- ✅ Récupération des tâches avec statut "To Do"
- ✅ Affichage du titre, description et lien direct
- ✅ Gestion des pièces jointes (images, documents)
- ✅ Téléchargement automatique des pièces jointes (optionnel)
- ✅ Support des descriptions formatées Jira (HTML/Markdown)
- ✅ Zéro dépendance externe (stdlib uniquement)

## Structure des données retournées

Chaque tâche contient :

- `id`: Identifiant unique Jira
- `key`: Référence de la tâche (ex: KAN-123)
- `title`: Titre de la tâche
- `description`: Description brute (texte)
- `status`: Statut actuel
- `attachments`: Liste des pièces jointes avec URLs
- `url`: Lien direct vers la tâche Jira

## Exemple de sortie

```
📋 3 tâche(s) trouvée(s) :

1. [KAN-42] Implémenter la nouvelle page d'accueil
   🔗 Lien: https://{email}.atlassian.net/browse/KAN-42
   📝 Description: Créer une nouvelle page d'accueil responsive avec les maquettes Figma...
   📎 Pièces jointes: homepage-mockup.png, specifications.pdf

2. [KAN-43] Corriger le bug de connexion
   🔗 Lien: https://{email}.atlassian.net/browse/KAN-43
   📝 Description: Les utilisateurs ne peuvent pas se connecter avec les comptes Google...
```

## Sécurité

Le token API est stocké localement dans le fichier `.env`. Ne partagez jamais ce fichier ni le token avec des tiers.
