# Gestion de Stock (Django)

## Installation
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000/

## Modules
- Tableau de bord
- Produits (ajout, modification, suppression, recherche)
- Catégories
- Fournisseurs
- Entrées et sorties de stock
- Alertes de stock faible

La base SQLite est créée automatiquement dans `db.sqlite3`.
