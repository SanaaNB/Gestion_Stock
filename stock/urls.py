
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="stock/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", views.dashboard, name="dashboard"),

    # Produits
    path("produits/", views.produits, name="produits"),
    path("produits/ajouter/", views.produit_ajouter, name="produit_ajouter"),
    path("produits/<int:pk>/modifier/", views.produit_modifier, name="produit_modifier"),
    path("produits/<int:pk>/supprimer/", views.produit_supprimer, name="produit_supprimer"),

    # Categories
    path("categories/", views.categories, name="categories"),
    path("categories/<int:pk>/modifier/", views.categorie_modifier, name="categorie_modifier"),
    path("categories/<int:pk>/supprimer/", views.categorie_supprimer, name="categorie_supprimer"),

    # Fournisseurs
    path("fournisseurs/", views.fournisseurs, name="fournisseurs"),
    path("fournisseurs/<int:pk>/modifier/", views.fournisseur_modifier, name="fournisseur_modifier"),
    path("fournisseurs/<int:pk>/supprimer/", views.fournisseur_supprimer, name="fournisseur_supprimer"),

    # Mouvements
    path("mouvements/", views.mouvements, name="mouvements"),
    path("mouvements/ajouter/", views.mouvement_ajouter, name="mouvement_ajouter"),
    path("mouvements/<int:pk>/details/", views.mouvement_details, name="mouvement_details"),
    path("mouvements/statistiques/", views.statistiques_mouvements, name="statistiques_mouvements"),

    # Alertes
    path("alertes/", views.alertes, name="alertes"),
]
