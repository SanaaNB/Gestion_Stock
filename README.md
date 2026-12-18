# Gestion de Stock – Application Web Django

## Présentation du projet

Gestion de Stock est une application web développée avec **Django (Python)** permettant de gérer les produits, les catégories, les fournisseurs et les mouvements de stock.

L'application dispose d'une interface de gestion et d'un tableau de bord permettant de suivre les opérations et les niveaux de stock.

## Technologies utilisées

- **Backend :** Python / Django
- **Base de données locale :** SQLite
- **Base de données Cloud :** Neon PostgreSQL
- **Hébergement Cloud :** Vercel
- **Gestion de versions :** Git / GitHub
- **Serveur :** Gunicorn
- **Fichiers statiques :** WhiteNoise

## Fonctionnalités principales

- Tableau de bord
- Gestion des produits : ajout, modification, suppression et recherche
- Gestion des catégories
- Gestion des fournisseurs
- Gestion des entrées et sorties de stock
- Alertes de stock faible
- Authentification et accès à l'administration

## Installation et exécution en local

### 1. Cloner le projet

```bash
git clone https://github.com/SanaaNB/Gestion_Stock.git
cd Gestion_Stock
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement virtuel

Sous Windows :

```bash
.venv\Scripts\activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Appliquer les migrations

```bash
python manage.py migrate
```

### 6. Créer un compte administrateur

```bash
python manage.py createsuperuser
```

### 7. Lancer le serveur

```bash
python manage.py runserver
```

Ouvrir l'application dans le navigateur :

http://127.0.0.1:8000/

## Configuration de la base de données

En environnement local, l'application utilise SQLite par défaut.

En environnement Cloud, elle utilise PostgreSQL via Neon.

La connexion à PostgreSQL est configurée à l'aide de la variable d'environnement :

- `DATABASE_URL`

Les variables de configuration sensibles, notamment `SECRET_KEY`, sont définies dans l'environnement de déploiement et ne doivent pas être publiées dans le dépôt GitHub.

## Déploiement Cloud

L'application est déployée sur **Vercel** et utilise **Neon PostgreSQL** comme système de gestion de base de données Cloud.

Lien public de l'application :

https://gestion-stock-self.vercel.app/

## Dépôt GitHub

Code source et historique des contributions :

https://github.com/SanaaNB/Gestion_Stock

## Équipe du projet

Projet réalisé dans le cadre d'un travail collaboratif avec GitHub.