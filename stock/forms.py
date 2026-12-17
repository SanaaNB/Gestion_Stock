
from django import forms
from .models import Produit, Categorie, Fournisseur, MouvementStock
from django.core.exceptions import ValidationError

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ["nom","reference","categorie","fournisseur","prix_achat","quantite","seuil_alerte"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    def clean_nom(self):
        nom = self.cleaned_data.get("nom")
        if not nom or not nom.strip():
            raise forms.ValidationError("Le nom du produit est obligatoire.")
        return nom.strip()
    def clean_reference(self):
        reference = self.cleaned_data.get("reference")
        reference = reference.strip().upper()
        # Vérifier si la référence existe déjà
        produits = Produit.objects.filter(reference__iexact=reference)
        if self.instance.pk:
            produits = produits.exclude(pk=self.instance.pk)
        if produits.exists():
            raise forms.ValidationError("Cette référence existe déjà.")
        return reference
    def clean_prix_achat(self):
        prix = self.cleaned_data.get("prix_achat")
        if prix is not None and prix < 0:
            raise forms.ValidationError("Le prix doit être positif.")
        return prix
    def clean_quantite(self):
        quantite = self.cleaned_data.get("quantite")
        if quantite is not None and quantite < 0:
            raise forms.ValidationError("La quantité ne peut pas être négative.")
        return quantite
    def clean_seuil_alerte(self):
        seuil = self.cleaned_data.get("seuil_alerte")
        if seuil is not None and seuil < 0:
            raise forms.ValidationError("Le seuil d'alerte doit être positif.")
        return seuil
    

class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ["nom", "description"]
        labels = {
            "nom": "Nom de la catégorie",
            "description": "Description",
        }
        widgets = {
            "nom": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ex. Informatique"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Description de la catégorie"
            }),
        }
    def clean_nom(self):
        nom = self.cleaned_data.get("nom", "").strip()
        if not nom:
            raise forms.ValidationError("Le nom de la catégorie est obligatoire.")
        categories = Categorie.objects.filter(nom__iexact=nom)
        if self.instance.pk:
            categories = categories.exclude(pk=self.instance.pk)
        if categories.exists():
            raise forms.ValidationError("Cette catégorie existe déjà.")
        return nom

class FournisseurForm(forms.ModelForm):

    class Meta:
        model = Fournisseur
        fields = ["nom", "telephone", "email", "adresse"]

        labels = {
            "nom": "Nom du fournisseur",
            "telephone": "Téléphone",
            "email": "Adresse e-mail",
            "adresse": "Adresse",
        }

        widgets = {
            "nom": forms.TextInput(attrs={
                "placeholder": "Ex. Fournisseur ABC"
            }),
            "telephone": forms.TextInput(attrs={
                "placeholder": "Ex. 0612345678"
            }),
            "email": forms.EmailInput(attrs={
                "placeholder": "Ex. contact@example.com"
            }),
            "adresse": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Adresse du fournisseur"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                "class": "form-control"
            })

        self.fields["nom"].required = True
        self.fields["nom"].widget.attrs["required"] = "required"

    def clean_nom(self):
        nom = self.cleaned_data.get("nom", "").strip()

        if not nom:
            raise ValidationError(
                "Le nom du fournisseur est obligatoire."
            )

        return nom

    def clean_telephone(self):
        telephone = self.cleaned_data.get("telephone", "")
        return telephone.strip()

    def clean_email(self):
        email = self.cleaned_data.get("email", "")
        return email.strip().lower()

    def clean_adresse(self):
        adresse = self.cleaned_data.get("adresse", "")
        return adresse.strip()

    
class MouvementStockForm(forms.ModelForm):

    class Meta:
        model = MouvementStock
        fields = [
            "produit",
            "type_mouvement",
            "quantite",
            "remarque"
        ]

        labels = {
            "produit": "Produit",
            "type_mouvement": "Type de mouvement",
            "quantite": "Quantité",
            "remarque": "Remarque",
        }

        widgets = {
            "produit": forms.Select(attrs={
                "class": "form-select"
            }),

            "type_mouvement": forms.Select(attrs={
                "class": "form-select"
            }),

            "quantite": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1"
            }),

            "remarque": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Remarque facultative"
            }),
        }

    def clean_quantite(self):
        quantite = self.cleaned_data.get("quantite")

        if quantite is None or quantite <= 0:
            raise forms.ValidationError(
                "La quantité doit être supérieure à zéro."
            )

        return quantite