from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("connexion/", auth_views.LoginView.as_view(template_name="stages/login.html"), name="login"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="logout"),

    path("etudiant/", views.etudiant_dashboard, name="etudiant_dashboard"),
    path("etudiant/stage/nouveau/", views.stage_create, name="stage_create"),
    path("etudiant/stage/<int:pk>/", views.etudiant_stage_detail, name="etudiant_stage_detail"),
    path("etudiant/stage/<int:stage_pk>/rapport/nouveau/", views.rapport_create, name="rapport_create"),

    path("enseignant/", views.enseignant_dashboard, name="enseignant_dashboard"),
    path("enseignant/stage/<int:pk>/", views.enseignant_stage_detail, name="enseignant_stage_detail"),
    path("enseignant/stage/<int:pk>/valider/", views.valider_stage, name="valider_stage"),
    path("enseignant/rapport/<int:pk>/commenter/", views.commenter_rapport, name="commenter_rapport"),

    path("scolarite/", views.scolarite_dashboard, name="scolarite_dashboard"),
    path("scolarite/stage/<int:pk>/affecter/", views.affecter_enseignant, name="affecter_enseignant"),

    path("direction/", views.direction_dashboard, name="direction_dashboard"),
    path("direction/consigne/nouvelle/", views.consigne_create, name="consigne_create"),
]
