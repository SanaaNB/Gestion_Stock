from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from .models import Produit, Categorie, Fournisseur, MouvementStock
from .forms import ProduitForm, CategorieForm, FournisseurForm, MouvementStockForm
from django.db.models import Q

def dashboard(request):
    nb_produits = Produit.objects.count()
    nb_categories = Categorie.objects.count()
    nb_fournisseurs = Fournisseur.objects.count()
    # Produits en stock faible
    stock_faible = Produit.objects.filter(
        quantite__gt=0,
        quantite__lte=models_F("seuil_alerte")
    )
    # Produits en rupture
    nb_rupture = Produit.objects.filter(
        quantite=0
    ).count()
    # Valeur totale du stock
    valeur_stock = Produit.objects.aggregate(
        total=Sum(
            models_F("prix_achat") * models_F("quantite")
        )
    )["total"] or 0
    # Statistiques des mouvements
    total_entrees = MouvementStock.objects.filter(
        type_mouvement="ENTREE"
    ).aggregate(
        total=Sum("quantite")
    )["total"] or 0
    total_sorties = MouvementStock.objects.filter(
        type_mouvement="SORTIE"
    ).aggregate(
        total=Sum("quantite")
    )["total"] or 0
    nb_mouvements = MouvementStock.objects.count()
    derniers_mouvements = MouvementStock.objects.select_related(
        "produit"
    ).order_by("-date_mouvement")[:5]
    context = {
        "nb_produits": nb_produits,
        "nb_categories": nb_categories,
        "nb_fournisseurs": nb_fournisseurs,
        "stock_faible": stock_faible,
        "nb_rupture": nb_rupture,
        "valeur_stock": valeur_stock,
        "total_entrees": total_entrees,
        "total_sorties": total_sorties,
        "nb_mouvements": nb_mouvements,
        "derniers_mouvements": derniers_mouvements,
    }
    return render(request,"stock/dashboard.html",context)

# Alias F() kept separate to make the query easy to read.
from django.db.models import F as models_F

def produits(request):
    q = request.GET.get("q", "").strip()
    liste = Produit.objects.select_related("categorie","fournisseur").order_by("nom")
    if q:
        liste = liste.filter(
            Q(nom__icontains=q) |
            Q(reference__icontains=q) |
            Q(categorie__nom__icontains=q) |
            Q(fournisseur__nom__icontains=q)
        )
    context = {
        "produits": liste,
        "q": q,
        "nombre_produits": liste.count()
    }
    return render(request, "stock/produits.html", context)

def produit_ajouter(request):
    form = ProduitForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Produit ajouté avec succès.")
        return redirect("produits")
    return render(request, "stock/form.html", {"form": form, "titre": "Ajouter un produit"})

def produit_modifier(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    form = ProduitForm(request.POST or None, instance=produit)
    if form.is_valid():
        form.save()
        messages.success(request, "Produit modifié.")
        return redirect("produits")
    return render(request, "stock/form.html", {"form": form, "titre": "Modifier le produit"})

def produit_supprimer(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if request.method == "POST":
        produit.delete()
        messages.success(request, "Produit supprimé.")
        return redirect("produits")
    return render(request, "stock/confirm_delete.html", {"objet": produit})

def categories(request):
    q = request.GET.get("q", "").strip()
    liste = Categorie.objects.all().order_by("nom")
    if q:
        liste = liste.filter(
            Q(nom__icontains=q) |
            Q(description__icontains=q)
        )
    form = CategorieForm()
    if request.method == "POST":
        form = CategorieForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,"Catégorie ajoutée avec succès.")
            return redirect("categories")
    context = {
        "categories": liste,
        "form": form,
        "q": q,
        "nombre_categories": liste.count()
    }
    return render(request,"stock/categories.html",context)


def categorie_modifier(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)
    form = CategorieForm(
        request.POST or None,
        instance=categorie
    )
    if form.is_valid():
        form.save()
        messages.success(request,"Catégorie modifiée avec succès.")
        return redirect("categories")
    return render(request,"stock/categorie_form.html",{"form": form,"titre": "Modifier une catégorie"})

def categorie_supprimer(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)
    if request.method == "POST":
        categorie.delete()
        messages.success(request,"Catégorie supprimée avec succès.")
        return redirect("categories")
    return render(request,"stock/categorie_confirm_delete.html",{"objet": categorie})

def fournisseurs(request):
    liste = Fournisseur.objects.all().order_by("nom")
    form = FournisseurForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Fournisseur ajouté.")
        return redirect("fournisseurs")
    return render(request, "stock/fournisseurs.html", {"fournisseurs": liste, "form": form})

@transaction.atomic
def mouvement_ajouter(request):
    form = MouvementStockForm(request.POST or None)
    if form.is_valid():
        mouvement = form.save(commit=False)
        produit = Produit.objects.select_for_update().get(pk=mouvement.produit.pk)
        if mouvement.type_mouvement == "SORTIE" and mouvement.quantite > produit.quantite:
            form.add_error("quantite", "Stock insuffisant pour cette sortie.")
        else:
            if mouvement.type_mouvement == "ENTREE":
                produit.quantite += mouvement.quantite
            else:
                produit.quantite -= mouvement.quantite
            produit.save()
            mouvement.save()
            messages.success(request, "Mouvement enregistré.")
            return redirect("mouvements")
    return render(request, "stock/form.html", {"form": form, "titre": "Ajouter un mouvement"})

def mouvements(request):
    liste = MouvementStock.objects.select_related("produit").order_by("-date_mouvement")
    return render(request, "stock/mouvements.html", {"mouvements": liste})


def alertes(request):
    etat = request.GET.get("etat", "tous")
    liste = Produit.objects.select_related(
        "categorie",
        "fournisseur"
    ).filter(
        quantite__lte=models_F("seuil_alerte")
    ).order_by("quantite")
    if etat == "rupture":
        liste = liste.filter(quantite=0)
    elif etat == "faible":
        liste = liste.filter(
            quantite__gt=0
        )
    context = {
        "produits": liste,
        "etat": etat,
        "nombre_alertes": liste.count(),
        "nombre_rupture": Produit.objects.filter(
            quantite=0
        ).count(),
        "nombre_faible": Produit.objects.filter(
            quantite__gt=0,
            quantite__lte=models_F("seuil_alerte")
        ).count(),
    }
    return render(request,"stock/alertes.html",context)