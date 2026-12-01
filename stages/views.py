from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count

from .models import Stage, Rapport, Consigne, Utilisateur
from .forms import (
    StageForm, AffectationForm, ValidationStageForm,
    RapportForm, CommentaireRapportForm, ConsigneForm
)
from .decorators import role_required


@login_required
def dashboard(request):
    destinations = {
        "ETUDIANT": "etudiant_dashboard",
        "ENSEIGNANT": "enseignant_dashboard",
        "SCOLARITE": "scolarite_dashboard",
        "DIRECTION": "direction_dashboard",
    }
    return redirect(destinations.get(request.user.role, "login"))


# ÉTUDIANT
@role_required("ETUDIANT")
def etudiant_dashboard(request):
    stages = Stage.objects.filter(etudiant=request.user).select_related("entreprise", "enseignant_referent")
    return render(request, "stages/etudiant/dashboard.html", {"stages": stages})


@role_required("ETUDIANT")
def stage_create(request):
    if request.method == "POST":
        form = StageForm(request.POST, request.FILES)
        if form.is_valid():
            stage = form.save(commit=False)
            stage.etudiant = request.user
            stage.save()
            messages.success(request, "Convention déposée. En attente d'affectation par la scolarité.")
            return redirect("etudiant_dashboard")
    else:
        form = StageForm()
    return render(request, "stages/etudiant/stage_form.html", {"form": form})


@role_required("ETUDIANT")
def etudiant_stage_detail(request, pk):
    stage = get_object_or_404(Stage, pk=pk, etudiant=request.user)
    return render(request, "stages/etudiant/stage_detail.html", {
        "stage": stage, "rapports": stage.rapports.all()
    })


@role_required("ETUDIANT")
def rapport_create(request, stage_pk):
    stage = get_object_or_404(Stage, pk=stage_pk, etudiant=request.user)
    if stage.statut != Stage.Statut.VALIDEE:
        messages.error(request, "Vous ne pouvez déposer un rapport que si la convention est validée.")
        return redirect("etudiant_stage_detail", pk=stage.pk)
    if request.method == "POST":
        form = RapportForm(request.POST, request.FILES)
        if form.is_valid():
            rapport = form.save(commit=False)
            rapport.stage = stage
            rapport.save()
            messages.success(request, "Rapport déposé.")
            return redirect("etudiant_stage_detail", pk=stage.pk)
    else:
        form = RapportForm()
    return render(request, "stages/etudiant/rapport_form.html", {"form": form, "stage": stage})


# ENSEIGNANT
@role_required("ENSEIGNANT")
def enseignant_dashboard(request):
    stages = Stage.objects.filter(enseignant_referent=request.user).select_related("etudiant", "entreprise")
    return render(request, "stages/enseignant/dashboard.html", {"stages": stages})


@role_required("ENSEIGNANT")
def enseignant_stage_detail(request, pk):
    stage = get_object_or_404(Stage, pk=pk, enseignant_referent=request.user)
    return render(request, "stages/enseignant/stage_detail.html", {
        "stage": stage, "rapports": stage.rapports.all()
    })


@role_required("ENSEIGNANT")
def valider_stage(request, pk):
    stage = get_object_or_404(Stage, pk=pk, enseignant_referent=request.user)
    if stage.statut != Stage.Statut.EN_ATTENTE_ENSEIGNANT:
        messages.error(request, "Cette convention n'est pas en attente de validation.")
        return redirect("enseignant_stage_detail", pk=stage.pk)
    if request.method == "POST":
        form = ValidationStageForm(request.POST)
        if form.is_valid():
            stage.statut = form.cleaned_data["decision"]
            stage.motif_refus = form.cleaned_data["motif_refus"] if stage.statut == "REFUSEE" else ""
            stage.save()
            messages.success(request, "Décision enregistrée.")
            return redirect("enseignant_stage_detail", pk=stage.pk)
    else:
        form = ValidationStageForm()
    return render(request, "stages/enseignant/valider.html", {"form": form, "stage": stage})


@role_required("ENSEIGNANT")
def commenter_rapport(request, pk):
    rapport = get_object_or_404(Rapport, pk=pk, stage__enseignant_referent=request.user)
    if request.method == "POST":
        form = CommentaireRapportForm(request.POST, instance=rapport)
        if form.is_valid():
            obj = form.save(commit=False)
            if obj.statut == Rapport.Statut.VALIDE and obj.date_validation is None:
                obj.date_validation = timezone.now()
            elif obj.statut != Rapport.Statut.VALIDE:
                obj.date_validation = None
            obj.save()
            messages.success(request, "Commentaire enregistré.")
            return redirect("enseignant_stage_detail", pk=rapport.stage.pk)
    else:
        form = CommentaireRapportForm(instance=rapport)
    return render(request, "stages/enseignant/commenter.html", {"form": form, "rapport": rapport})


# SCOLARITÉ
@role_required("SCOLARITE")
def scolarite_dashboard(request):
    stages = Stage.objects.select_related("etudiant", "entreprise", "enseignant_referent")
    stats = {
        "total": stages.count(),
        "en_attente_scolarite": stages.filter(statut=Stage.Statut.EN_ATTENTE_SCOLARITE).count(),
        "en_attente_enseignant": stages.filter(statut=Stage.Statut.EN_ATTENTE_ENSEIGNANT).count(),
        "validees": stages.filter(statut=Stage.Statut.VALIDEE).count(),
        "refusees": stages.filter(statut=Stage.Statut.REFUSEE).count(),
    }
    return render(request, "stages/scolarite/dashboard.html", {"stages": stages, "stats": stats})


@role_required("SCOLARITE")
def affecter_enseignant(request, pk):
    stage = get_object_or_404(Stage, pk=pk)
    if stage.statut != Stage.Statut.EN_ATTENTE_SCOLARITE:
        messages.error(request, "Ce stage a déjà été transmis ou traité.")
        return redirect("scolarite_dashboard")
    if request.method == "POST":
        form = AffectationForm(request.POST, instance=stage)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.statut = Stage.Statut.EN_ATTENTE_ENSEIGNANT
            obj.save()
            messages.success(request, "Enseignant affecté.")
            return redirect("scolarite_dashboard")
    else:
        form = AffectationForm(instance=stage)
    return render(request, "stages/scolarite/affecter.html", {"form": form, "stage": stage})


# DIRECTION
@role_required("DIRECTION")
def direction_dashboard(request):
    stages = Stage.objects.all()
    rapports = Rapport.objects.all()
    stats = {
        "total_stages": stages.count(),
        "stages_en_cours": stages.filter(statut=Stage.Statut.VALIDEE).count(),
        "stages_en_attente": stages.filter(
            statut__in=[Stage.Statut.EN_ATTENTE_SCOLARITE, Stage.Statut.EN_ATTENTE_ENSEIGNANT]
        ).count(),
        "rapports_soumis": rapports.count(),
        "rapports_valides": rapports.filter(statut=Rapport.Statut.VALIDE).count(),
    }
    par_enseignant = Utilisateur.objects.filter(role="ENSEIGNANT").annotate(
        nb_stages=Count("stages_suivis")
    )
    stages_sans_rapport = stages.filter(statut=Stage.Statut.VALIDEE, rapports__isnull=True)
    consignes = Consigne.objects.all()[:10]
    return render(request, "stages/direction/dashboard.html", {
        "stats": stats, "par_enseignant": par_enseignant,
        "stages_sans_rapport": stages_sans_rapport, "consignes": consignes
    })


@role_required("DIRECTION")
def consigne_create(request):
    if request.method == "POST":
        form = ConsigneForm(request.POST)
        if form.is_valid():
            consigne = form.save(commit=False)
            consigne.direction_emetteur = request.user
            consigne.save()
            messages.success(request, "Consigne envoyée.")
            return redirect("direction_dashboard")
    else:
        form = ConsigneForm()
    return render(request, "stages/direction/consigne_form.html", {"form": form})
