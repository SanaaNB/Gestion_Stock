from django.contrib import messages
from django.db import transaction
from django.db.models import Sum , Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Produit, Categorie, Fournisseur, MouvementStock
from .forms import ProduitForm, CategorieForm, FournisseurForm, MouvementStockForm
from django.contrib.auth.decorators import login_required, user_passes_test

@login_required
def dashboard(request):
    context = {
        "nb_produits": Produit.objects.count(),
        "nb_categories": Categorie.objects.count(),
        "nb_fournisseurs": Fournisseur.objects.count(),
        "stock_faible": Produit.objects.filter(quantite__lte=models_F("seuil_alerte")),
        "derniers_mouvements": MouvementStock.objects.select_related("produit").order_by("-date_mouvement")[:5],
    }
    return render(request, "stock/dashboard.html", context)

# Alias F() kept separate to make the query easy to read.
from django.db.models import F as models_F

@login_required
def produits(request):
    q = request.GET.get("q", "")
    liste = Produit.objects.select_related("categorie", "fournisseur").order_by("nom")
    if q:
        liste = liste.filter(nom__icontains=q) | liste.filter(reference__icontains=q)
    return render(request, "stock/produits.html", {"produits": liste, "q": q})

@login_required
def produit_ajouter(request):
    form = ProduitForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Produit ajouté avec succès.")
        return redirect("produits")
    return render(request, "stock/form.html", {"form": form, "titre": "Ajouter un produit"})

@login_required
def produit_modifier(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    form = ProduitForm(request.POST or None, instance=produit)
    if form.is_valid():
        form.save()
        messages.success(request, "Produit modifié.")
        return redirect("produits")
    return render(request, "stock/form.html", {"form": form, "titre": "Modifier le produit"})

@login_required
@user_passes_test(lambda user: user.is_staff)
def produit_supprimer(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if request.method == "POST":
        produit.delete()
        messages.success(request, "Produit supprimé.")
        return redirect("produits")
    return render(request, "stock/confirm_delete.html", {"objet": produit})

@login_required
def categories(request):
    liste = Categorie.objects.all().order_by("nom")
    form = CategorieForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Catégorie ajoutée.")
        return redirect("categories")
    return render(request, "stock/categories.html", {"categories": liste, "form": form})


@login_required
@user_passes_test(lambda user: user.is_staff)
def categorie_supprimer(request, pk):

    categorie = get_object_or_404(Categorie, pk=pk)

    if request.method == "POST":
        categorie.delete()

        messages.success(
            request,
            "Catégorie supprimée avec succès."
        )

        return redirect("categories")

    return render(
        request,
        "stock/categorie_confirm_delete.html",
        {"objet": categorie}
    )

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
            messages.success(
                request,
                "Fournisseur ajouté avec succès."
            )
            return redirect("fournisseurs")

    context = {
        "fournisseurs": liste,
        "form": form,
        "q": q,
        "nombre_fournisseurs": liste.count(),
    }

    return render(
        request,
        "stock/fournisseurs.html",
        context
    )


@login_required
def fournisseur_modifier(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)

    form = FournisseurForm(
        request.POST or None,
        instance=fournisseur
    )

    if form.is_valid():
        form.save()
        messages.success(
            request,
            "Fournisseur modifié avec succès."
        )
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

        messages.success(
            request,
            "Fournisseur supprimé avec succès."
        )

        return redirect("fournisseurs")

    return render(
        request,
        "stock/fournisseur_confirm_delete.html",
        {"objet": fournisseur}
    )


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
            "titre": "Ajouter un mouvement"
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

    # Recherche par produit
    if q:
        liste = liste.filter(
            Q(produit__nom__icontains=q) |
            Q(produit__reference__icontains=q)
        )

    # Filtrage par type
    if type_mvt in ["ENTREE", "SORTIE"]:
        liste = liste.filter(
            type_mouvement=type_mvt
        )

    # Filtrage par date de début
    if date_debut:
        liste = liste.filter(
            date_mouvement__date__gte=date_debut
        )

    # Filtrage par date de fin
    if date_fin:
        liste = liste.filter(
            date_mouvement__date__lte=date_fin
        )

    context = {
        "mouvements": liste,
        "q": q,
        "type_mvt": type_mvt,
        "date_debut": date_debut,
        "date_fin": date_fin,
    }

    return render(
        request,
        "stock/mouvements.html",
        context
    )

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
    ).aggregate(
        total=Sum("quantite")
    )["total"] or 0

    sorties = MouvementStock.objects.filter(
        type_mouvement="SORTIE"
    ).aggregate(
        total=Sum("quantite")
    )["total"] or 0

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