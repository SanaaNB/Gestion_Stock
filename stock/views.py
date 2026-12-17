
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Sum, Q, F as models_F
from django.shortcuts import render, redirect, get_object_or_404

from .models import Produit, Categorie, Fournisseur, MouvementStock
from .forms import (
    ProduitForm,
    CategorieForm,
    FournisseurForm,
    MouvementStockForm,
)


@login_required
def dashboard(request):
    nb_produits = Produit.objects.count()
    nb_categories = Categorie.objects.count()
    nb_fournisseurs = Fournisseur.objects.count()

    stock_faible = Produit.objects.filter(
        quantite__gt=0,
        quantite__lte=models_F("seuil_alerte")
    )

    nb_rupture = Produit.objects.filter(quantite=0).count()

    valeur_stock = Produit.objects.aggregate(
        total=Sum(models_F("prix_achat") * models_F("quantite"))
    )["total"] or 0

    total_entrees = MouvementStock.objects.filter(
        type_mouvement="ENTREE"
    ).aggregate(total=Sum("quantite"))["total"] or 0

    total_sorties = MouvementStock.objects.filter(
        type_mouvement="SORTIE"
    ).aggregate(total=Sum("quantite"))["total"] or 0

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

    return render(request, "stock/dashboard.html", context)


# =========================
# PRODUITS
# =========================

@login_required
def produits(request):
    q = request.GET.get("q", "").strip()

    liste = Produit.objects.select_related(
        "categorie", "fournisseur"
    ).order_by("nom")

    if q:
        liste = liste.filter(
            Q(nom__icontains=q)
            | Q(reference__icontains=q)
            | Q(categorie__nom__icontains=q)
            | Q(fournisseur__nom__icontains=q)
        )

    context = {
        "produits": liste,
        "q": q,
        "nombre_produits": liste.count(),
    }

    return render(request, "stock/produits.html", context)


@login_required
def produit_ajouter(request):
    form = ProduitForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(request, "Produit ajouté avec succès.")
        return redirect("produits")

    return render(
        request,
        "stock/form.html",
        {"form": form, "titre": "Ajouter un produit"}
    )


@login_required
def produit_modifier(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    form = ProduitForm(request.POST or None, instance=produit)

    if form.is_valid():
        form.save()
        messages.success(request, "Produit modifié.")
        return redirect("produits")

    return render(
        request,
        "stock/form.html",
        {"form": form, "titre": "Modifier le produit"}
    )


@login_required
@user_passes_test(lambda user: user.is_staff)
def produit_supprimer(request, pk):
    produit = get_object_or_404(Produit, pk=pk)

    if request.method == "POST":
        produit.delete()
        messages.success(request, "Produit supprimé.")
        return redirect("produits")

    return render(
        request,
        "stock/confirm_delete.html",
        {"objet": produit}
    )


# =========================
# CATEGORIES
# =========================

@login_required
def categories(request):
    q = request.GET.get("q", "").strip()
    liste = Categorie.objects.all().order_by("nom")

    if q:
        liste = liste.filter(
            Q(nom__icontains=q) | Q(description__icontains=q)
        )

    form = CategorieForm()

    if request.method == "POST":
        form = CategorieForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie ajoutée avec succès.")
            return redirect("categories")

    context = {
        "categories": liste,
        "form": form,
        "q": q,
        "nombre_categories": liste.count(),
    }

    return render(request, "stock/categories.html", context)


@login_required
def categorie_modifier(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)

    form = CategorieForm(
        request.POST or None,
        instance=categorie
    )

    if form.is_valid():
        form.save()
        messages.success(request, "Catégorie modifiée avec succès.")
        return redirect("categories")

    return render(
        request,
        "stock/categorie_form.html",
        {
            "form": form,
            "titre": "Modifier une catégorie",
        }
    )


@login_required
@user_passes_test(lambda user: user.is_staff)
def categorie_supprimer(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)

    if request.method == "POST":
        categorie.delete()
        messages.success(request, "Catégorie supprimée avec succès.")
        return redirect("categories")

    return render(
        request,
        "stock/categorie_confirm_delete.html",
        {"objet": categorie}
    )


# =========================
# FOURNISSEURS
# =========================

@login_required
def fournisseurs(request):
    q = request.GET.get("q", "").strip()
    liste = Fournisseur.objects.all().order_by("nom")

    if q:
        liste = liste.filter(
            Q(nom__icontains=q)
            | Q(telephone__icontains=q)
            | Q(email__icontains=q)
            | Q(adresse__icontains=q)
        )

    form = FournisseurForm()

    if request.method == "POST":
        form = FournisseurForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Fournisseur ajouté avec succès.")
            return redirect("fournisseurs")

    context = {
        "fournisseurs": liste,
        "form": form,
        "q": q,
        "nombre_fournisseurs": liste.count(),
    }

    return render(request, "stock/fournisseurs.html", context)


@login_required
def fournisseur_modifier(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)

    form = FournisseurForm(
        request.POST or None,
        instance=fournisseur
    )

    if form.is_valid():
        form.save()
        messages.success(request, "Fournisseur modifié avec succès.")
        return redirect("fournisseurs")

    return render(
        request,
        "stock/fournisseur_form.html",
        {
            "form": form,
            "titre": "Modifier un fournisseur",
        }
    )


@login_required
@user_passes_test(lambda user: user.is_staff)
def fournisseur_supprimer(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)

    if request.method == "POST":
        fournisseur.delete()
        messages.success(request, "Fournisseur supprimé avec succès.")
        return redirect("fournisseurs")

    return render(
        request,
        "stock/fournisseur_confirm_delete.html",
        {"objet": fournisseur}
    )


# =========================
# MOUVEMENTS DE STOCK
# =========================

@login_required
@transaction.atomic
def mouvement_ajouter(request):
    form = MouvementStockForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        mouvement = form.save(commit=False)

        produit = Produit.objects.select_for_update().get(
            pk=mouvement.produit.pk
        )

        if (
            mouvement.type_mouvement == "SORTIE"
            and mouvement.quantite > produit.quantite
        ):
            form.add_error(
                "quantite",
                "Stock insuffisant pour cette sortie."
            )
        else:
            if mouvement.type_mouvement == "ENTREE":
                produit.quantite += mouvement.quantite

            elif mouvement.type_mouvement == "SORTIE":
                produit.quantite -= mouvement.quantite

            produit.save()
            mouvement.save()

            messages.success(
                request,
                "Mouvement enregistré avec succès."
            )

            return redirect("mouvements")

    return render(
        request,
        "stock/form.html",
        {
            "form": form,
            "titre": "Ajouter un mouvement",
        }
    )


@login_required
def mouvements(request):
    q = request.GET.get("q", "").strip()
    type_mvt = request.GET.get("type", "")
    date_debut = request.GET.get("date_debut", "")
    date_fin = request.GET.get("date_fin", "")

    liste = MouvementStock.objects.select_related(
        "produit"
    ).order_by("-date_mouvement")

    if q:
        liste = liste.filter(
            Q(produit__nom__icontains=q)
            | Q(produit__reference__icontains=q)
        )

    if type_mvt in ["ENTREE", "SORTIE"]:
        liste = liste.filter(type_mouvement=type_mvt)

    if date_debut:
        liste = liste.filter(date_mouvement__date__gte=date_debut)

    if date_fin:
        liste = liste.filter(date_mouvement__date__lte=date_fin)

    context = {
        "mouvements": liste,
        "q": q,
        "type_mvt": type_mvt,
        "date_debut": date_debut,
        "date_fin": date_fin,
    }

    return render(request, "stock/mouvements.html", context)


@login_required
def mouvement_details(request, pk):
    mouvement = get_object_or_404(
        MouvementStock.objects.select_related("produit"),
        pk=pk
    )

    return render(
        request,
        "stock/mouvement_details.html",
        {"mouvement": mouvement}
    )


@login_required
def statistiques_mouvements(request):
    entrees = MouvementStock.objects.filter(
        type_mouvement="ENTREE"
    ).aggregate(total=Sum("quantite"))["total"] or 0

    sorties = MouvementStock.objects.filter(
        type_mouvement="SORTIE"
    ).aggregate(total=Sum("quantite"))["total"] or 0

    nombre_entrees = MouvementStock.objects.filter(
        type_mouvement="ENTREE"
    ).count()

    nombre_sorties = MouvementStock.objects.filter(
        type_mouvement="SORTIE"
    ).count()

    context = {
        "entrees": entrees,
        "sorties": sorties,
        "nombre_entrees": nombre_entrees,
        "nombre_sorties": nombre_sorties,
        "difference": entrees - sorties,
    }

    return render(
        request,
        "stock/statistiques_mouvements.html",
        context
    )


# =========================
# ALERTES DE STOCK
# =========================

@login_required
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
        liste = liste.filter(quantite__gt=0)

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

    return render(request, "stock/alertes.html", context)
