from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="stock/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("produits/", views.produits, name="produits"),
    path("produits/ajouter/", views.produit_ajouter, name="produit_ajouter"),
    path("produits/<int:pk>/modifier/", views.produit_modifier, name="produit_modifier"),
    path("produits/<int:pk>/supprimer/", views.produit_supprimer, name="produit_supprimer"),
    path("categories/", views.categories, name="categories"),
    path("categories/<int:pk>/modifier/",views.categorie_modifier,name="categorie_modifier"),
    path("categories/<int:pk>/supprimer/",views.categorie_supprimer,name="categorie_supprimer"),
    path("fournisseurs/", views.fournisseurs, name="fournisseurs"),
    path("mouvements/", views.mouvements, name="mouvements"),
    path("mouvements/ajouter/", views.mouvement_ajouter, name="mouvement_ajouter"),
    path("alertes/",views.alertes,name="alertes"),
]
