from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ServiceForm
from .models import Category, Service


def home(request):
    services = Service.objects.filter(is_active=True).select_related("provider", "category")
    query, category = request.GET.get("q", ""), request.GET.get("category", "")
    if query:
        services = services.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(city__icontains=query)
        )
    if category:
        services = services.filter(category__slug=category)
    return render(
        request,
        "marketplace/home.html",
        {
            "services": services[:18],
            "categories": Category.objects.all(),
            "query": query,
            "selected_category": category,
        },
    )


def service_detail(request, pk):
    return render(
        request,
        "marketplace/service_detail.html",
        {
            "service": get_object_or_404(
                Service.objects.select_related("provider__provider_profile", "category"),
                pk=pk,
                is_active=True,
            )
        },
    )


@login_required
def provider_services(request):
    if not request.user.is_provider:
        raise Http404
    return render(
        request,
        "marketplace/provider_services.html",
        {"services": request.user.services.select_related("category")},
    )


@login_required
def service_create(request):
    if not request.user.is_provider:
        raise Http404
    form = ServiceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        service = form.save(commit=False)
        service.provider = request.user
        service.save()
        messages.success(request, "Service published.")
        return redirect("marketplace:provider_services")
    return render(request, "marketplace/service_form.html", {"form": form, "title": "Add service"})


@login_required
def service_edit(request, pk):
    service = get_object_or_404(Service, pk=pk, provider=request.user)
    form = ServiceForm(request.POST or None, instance=service)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Service updated.")
        return redirect("marketplace:provider_services")
    return render(request, "marketplace/service_form.html", {"form": form, "title": "Edit service"})


# Create your views here.
