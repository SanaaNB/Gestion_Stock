from django.contrib import admin
from .models import Categorie, Fournisseur, Produit, MouvementStock

admin.site.register(Categorie)
admin.site.register(Fournisseur)
admin.site.register(Produit)
admin.site.register(MouvementStock)
