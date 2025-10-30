# petitions/views.py
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import F, Q
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Petition, Signature
from .forms import UserPetitionForm, AdminPetitionForm, SignatureForm, SignupForm


def index(request):
    petitions = Petition.objects.order_by("-created_at")
    return render(request, "index.html", {"petitions": petitions, "title": "Petitions"})


def detail(request, pid):
    petition = get_object_or_404(Petition, pk=pid)
    already_signed = False
    if request.user.is_authenticated:
        already_signed = Signature.objects.filter(petition=petition, user=request.user).exists()
    ctx = {
        "petition": petition,
        "title": petition.title,
        "already_signed": already_signed,
        "sig_form": SignatureForm(),
    }
    return render(request, "detail.html", ctx)


def search(request):
    q = request.GET.get("q", "")
    qs = Petition.objects.all()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(text__icontains=q))
    return render(request, "index.html", {"petitions": qs, "q": q, "title": "Search results"})


def api_list(request):
    data = list(Petition.objects.values("id", "title", "status", "created_at", "signatures_count"))
    return JsonResponse(data, safe=False)


def is_staff(user):
    return user.is_authenticated and user.is_staff


# ---- Create Petition (any logged-in user; force status=open) ----
@login_required
def petition_create(request):
    # staff can use the admin form (with status), but on create we still default to open for everyone
    FormClass = AdminPetitionForm if is_staff(request.user) else UserPetitionForm
    if request.method == "POST":
        form = FormClass(request.POST)
        if form.is_valid():
            petition = form.save(commit=False)
            if not is_staff(request.user):
                petition.status = "open"  # enforce open for regular users
            petition.save()
            return redirect("home")
    else:
        form = FormClass()
    return render(request, "petition_form.html", {"form": form, "title": "Create petition"})


# ---- Edit/Delete Petition (admin only) ----
@user_passes_test(is_staff)
def petition_update(request, pid):
    petition = get_object_or_404(Petition, pk=pid)
    if request.method == "POST":
        form = AdminPetitionForm(request.POST, instance=petition)
        if form.is_valid():
            form.save()
            return redirect("petition_detail", pid=petition.id)
    else:
        form = AdminPetitionForm(instance=petition)
    return render(request, "petition_form.html", {"form": form, "title": "Edit petition"})


@user_passes_test(is_staff)
def petition_delete(request, pid):
    petition = get_object_or_404(Petition, pk=pid)
    if request.method == "POST":
        petition.delete()
        return redirect("home")
    return render(request, "petition_confirm_delete.html", {"petition": petition, "title": "Delete petition"})


# ---- Sign petition (login required, one per user, only if open) ----
@login_required
def signature_create(request, pid):
    petition = get_object_or_404(Petition, pk=pid)

    # if closed -> no signing
    if petition.status != "open":
        return redirect("petition_detail", pid=petition.id)

    # one signature per user
    if Signature.objects.filter(petition=petition, user=request.user).exists():
        return redirect("petition_detail", pid=petition.id)

    if request.method == "POST":
        form = SignatureForm(request.POST)
        if form.is_valid():
            sig = form.save(commit=False)
            sig.petition = petition
            sig.user = request.user
            sig.full_name = request.user.username
            sig.email = request.user.email or f"{request.user.username}@example.local"
            sig.save()
            Petition.objects.filter(pk=petition.id).update(signatures_count=F("signatures_count") + 1)
            return redirect("petition_detail", pid=petition.id)
    else:
        form = SignatureForm()

    return render(request, "signature_form.html", {"form": form, "petition": petition, "title": "Sign petition"})


# ---- Signup ----
def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = SignupForm()
    return render(request, "registration/signup.html", {"form": form, "title": "Sign up"})
