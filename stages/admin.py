from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, Entreprise, Stage, Rapport, Consigne


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Rôle", {"fields": ("role", "telephone")}),)
    list_display = ("username", "first_name", "last_name", "role", "email")


@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ("nom", "adresse", "contact")
    search_fields = ("nom",)


@admin.register(Stage)
class StageAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "entreprise", "date_debut", "date_fin", "statut", "enseignant_referent")
    list_filter = ("statut",)
    search_fields = ("etudiant__username", "entreprise__nom")


admin.site.register(Rapport)
admin.site.register(Consigne)
