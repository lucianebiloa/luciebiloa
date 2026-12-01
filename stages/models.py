from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ETUDIANT = "ETUDIANT", "Étudiant"
        ENSEIGNANT = "ENSEIGNANT", "Enseignant référent"
        SCOLARITE = "SCOLARITE", "Scolarité"
        DIRECTION = "DIRECTION", "Direction"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ETUDIANT)
    telephone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"


class Entreprise(models.Model):
    nom = models.CharField(max_length=150)
    adresse = models.CharField(max_length=255, blank=True)
    contact = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.nom


class Stage(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE_SCOLARITE = "EN_ATTENTE_SCOLARITE", "En attente (scolarité)"
        EN_ATTENTE_ENSEIGNANT = "EN_ATTENTE_ENSEIGNANT", "En attente (enseignant)"
        VALIDEE = "VALIDEE", "Validée"
        REFUSEE = "REFUSEE", "Refusée"

    etudiant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="stages", limit_choices_to={"role": "ETUDIANT"}
    )
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name="stages")
    date_debut = models.DateField()
    date_fin = models.DateField()
    fichier_convention = models.FileField(upload_to="conventions/", blank=True, null=True)
    enseignant_referent = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="stages_suivis",
        limit_choices_to={"role": "ENSEIGNANT"}
    )
    statut = models.CharField(
        max_length=30, choices=Statut.choices,
        default=Statut.EN_ATTENTE_SCOLARITE
    )
    motif_refus = models.TextField(blank=True)
    date_depot = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_depot"]

    def __str__(self):
        return f"Stage {self.etudiant} @ {self.entreprise}"


class Rapport(models.Model):
    class Statut(models.TextChoices):
        SOUMIS = "SOUMIS", "Soumis"
        A_CORRIGER = "A_CORRIGER", "À corriger"
        VALIDE = "VALIDE", "Validé"

    stage = models.ForeignKey(Stage, on_delete=models.CASCADE, related_name="rapports")
    titre = models.CharField(max_length=200)
    fichier = models.FileField(upload_to="rapports/", blank=True, null=True)
    contenu = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.SOUMIS)
    commentaire = models.TextField(blank=True)
    date_soumission = models.DateTimeField(auto_now_add=True)
    date_validation = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-date_soumission"]

    def __str__(self):
        return f"{self.titre} ({self.stage})"


class Consigne(models.Model):
    direction_emetteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="consignes_emises", limit_choices_to={"role": "DIRECTION"}
    )
    message = models.TextField()
    date_limite = models.DateField(null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]

    def __str__(self):
        return f"Consigne du {self.date_creation:%d/%m/%Y}"
