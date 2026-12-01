from django import forms
from .models import Stage, Rapport, Consigne, Utilisateur


class StageForm(forms.ModelForm):
    class Meta:
        model = Stage
        fields = ["entreprise", "date_debut", "date_fin", "fichier_convention"]
        widgets = {
            "date_debut": forms.DateInput(attrs={"type": "date"}),
            "date_fin": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        debut = cleaned_data.get("date_debut")
        fin = cleaned_data.get("date_fin")
        if debut and fin and fin < debut:
            self.add_error("date_fin", "La date de fin doit être postérieure à la date de début.")
        return cleaned_data


class AffectationForm(forms.ModelForm):
    class Meta:
        model = Stage
        fields = ["enseignant_referent"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["enseignant_referent"].queryset = Utilisateur.objects.filter(role="ENSEIGNANT")
        self.fields["enseignant_referent"].label = "Enseignant référent"


class ValidationStageForm(forms.Form):
    decision = forms.ChoiceField(
        choices=[("VALIDEE", "Valider"), ("REFUSEE", "Refuser")],
        widget=forms.RadioSelect, label="Décision"
    )
    motif_refus = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}),
        required=False, label="Motif (si refus)"
    )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("decision") == "REFUSEE" and not cleaned_data.get("motif_refus", "").strip():
            self.add_error("motif_refus", "Le motif est obligatoire en cas de refus.")
        return cleaned_data


class RapportForm(forms.ModelForm):
    class Meta:
        model = Rapport
        fields = ["titre", "fichier", "contenu"]
        widgets = {"contenu": forms.Textarea(attrs={"rows": 5})}


class CommentaireRapportForm(forms.ModelForm):
    class Meta:
        model = Rapport
        fields = ["statut", "commentaire"]
        widgets = {"commentaire": forms.Textarea(attrs={"rows": 4})}


class ConsigneForm(forms.ModelForm):
    class Meta:
        model = Consigne
        fields = ["message", "date_limite"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
            "date_limite": forms.DateInput(attrs={"type": "date"}),
        }
