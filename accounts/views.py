from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from .forms import (
    DeliveryProfileForm,
    FaceVerificationForm,
    MerchantProfileForm,
    ProviderProfileForm,
    SignUpForm,
    VerificationDocumentForm,
    WorkingHoursForm,
)
from .models import (
    DeliveryPartnerProfile,
    FaceVerification,
    MerchantProfile,
    ProviderProfile,
    VerificationDocument,
    WorkingHours,
)


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        if user.is_provider:
            ProviderProfile.objects.create(
                user=user, business_name=user.get_full_name() or user.username
            )
        elif user.is_merchant:
            MerchantProfile.objects.create(
                user=user, store_name=user.get_full_name() or user.username
            )
        elif user.is_delivery_partner:
            DeliveryPartnerProfile.objects.create(user=user)
        login(request, user)
        messages.success(request, "Your account is ready.")
        return redirect("dashboard:home")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def provider_profile(request):
    if not request.user.is_provider:
        return redirect("dashboard:home")
    profile, _ = ProviderProfile.objects.get_or_create(
        user=request.user, defaults={"business_name": request.user.username}
    )
    form = ProviderProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Provider profile updated.")
        return redirect("accounts:provider_profile")
    return render(request, "accounts/provider_profile.html", {"form": form})


@login_required
def role_profile(request):
    if request.user.is_provider:
        return redirect("accounts:provider_profile")
    profile_model, form_class, defaults = (
        (MerchantProfile, MerchantProfileForm, {"store_name": request.user.username})
        if request.user.is_merchant
        else (DeliveryPartnerProfile, DeliveryProfileForm, {})
    )
    if not (request.user.is_merchant or request.user.is_delivery_partner):
        raise Http404
    profile, _ = profile_model.objects.get_or_create(user=request.user, defaults=defaults)
    form = form_class(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("accounts:role_profile")
    return render(request, "accounts/provider_profile.html", {"form": form})


@login_required
def submit_verification(request):
    if not (
        request.user.is_provider or request.user.is_merchant or request.user.is_delivery_partner
    ):
        raise Http404
    form = VerificationDocumentForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.user = request.user
        document.save()
        messages.success(request, "Document submitted for private admin review.")
        return redirect("dashboard:home")
    return render(request, "accounts/verification_form.html", {"form": form})


@login_required
def private_document(request, pk):
    if not request.user.is_staff:
        raise Http404
    document = get_object_or_404(VerificationDocument, pk=pk)
    return FileResponse(
        document.document_file.open("rb"),
        as_attachment=True,
        filename=document.document_file.name.rsplit("/", 1)[-1],
    )


@login_required
def submit_face_verification(request):
    if not (
        request.user.is_provider or request.user.is_merchant or request.user.is_delivery_partner
    ):
        raise Http404
    current = getattr(request.user, "face_verification", None)
    form = FaceVerificationForm(request.POST or None, request.FILES or None, instance=current)
    if request.method == "POST" and form.is_valid():
        verification = form.save(commit=False)
        verification.user = request.user
        verification.status = FaceVerification.Status.PENDING
        verification.admin_note = ""
        verification.reviewed_at = None
        verification.save()
        messages.success(request, "Selfie verification submitted for private staff review.")
        return redirect("dashboard:home")
    return render(
        request, "accounts/face_verification_form.html", {"form": form, "current": current}
    )


@login_required
def private_face_file(request, pk, file_type):
    if not request.user.is_staff:
        raise Http404
    verification = get_object_or_404(FaceVerification, pk=pk)
    file_field = (
        verification.selfie_file
        if file_type == "selfie"
        else verification.liveness_video if file_type == "liveness" else None
    )
    if not file_field:
        raise Http404
    return FileResponse(
        file_field.open("rb"), as_attachment=True, filename=file_field.name.rsplit("/", 1)[-1]
    )


@login_required
def working_hours(request):
    if not request.user.is_provider:
        raise Http404
    profile, _ = ProviderProfile.objects.get_or_create(
        user=request.user, defaults={"business_name": request.user.username}
    )
    form = WorkingHoursForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        entry.provider = profile
        WorkingHours.objects.update_or_create(
            provider=profile,
            weekday=entry.weekday,
            defaults={
                "opens_at": entry.opens_at,
                "closes_at": entry.closes_at,
                "is_available": entry.is_available,
            },
        )
        messages.success(request, "Working hours saved.")
        return redirect("accounts:working_hours")
    return render(
        request,
        "accounts/working_hours.html",
        {"form": form, "entries": profile.working_hours.all()},
    )


# Create your views here.
