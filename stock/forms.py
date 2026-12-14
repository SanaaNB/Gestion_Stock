from django import forms
from .models import Produit, Categorie, Fournisseur, MouvementStock

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ["nom", "reference", "categorie", "fournisseur", "prix_achat", "quantite", "seuil_alerte"]

class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ["nom", "description"]

class FournisseurForm(forms.ModelForm):
    class Meta:
        model = Fournisseur
        fields = ["nom", "telephone", "email", "adresse"]

class MouvementStockForm(forms.ModelForm):
    class Meta:
        model = MouvementStock
        fields = ["produit", "type_mouvement", "quantite", "remarque"]
