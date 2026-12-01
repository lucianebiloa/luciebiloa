from django.core.management.base import BaseCommand
from stages.models import Utilisateur, Entreprise


class Command(BaseCommand):
    help = "Crée des utilisateurs et des entreprises de démonstration"

    def handle(self, *args, **kwargs):
        comptes = [
            ("etudiant1", "ETUDIANT", "Paul", "Kamga"),
            ("etudiant2", "ETUDIANT", "Aïcha", "Ngo"),
            ("enseignant1", "ENSEIGNANT", "Joseph", "Mbarga"),
            ("enseignant2", "ENSEIGNANT", "Marie", "Fouda"),
            ("scolarite1", "SCOLARITE", "Service", "Scolarité"),
            ("direction1", "DIRECTION", "Directeur", "ESTLC"),
        ]

        for username, role, first, last in comptes:
            user, created = Utilisateur.objects.get_or_create(
                username=username,
                defaults={"role": role, "first_name": first, "last_name": last},
            )
            if created:
                user.set_password("demo1234")
                user.save()
                self.stdout.write(f"Créé : {username} / demo1234 ({role})")
            else:
                self.stdout.write(f"Existe déjà : {username}")

        entreprises = [
            ("Camtel", "Yaoundé"),
            ("Orange CM", "Douala"),
            ("CAMRAIL", "Douala"),
        ]
        for nom, adresse in entreprises:
            Entreprise.objects.get_or_create(nom=nom, defaults={"adresse": adresse})

        self.stdout.write(self.style.SUCCESS("Données de démonstration prêtes."))
