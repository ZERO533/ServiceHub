from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from marketplace.models import Service
from .forms import BookingForm, ComplaintForm, RefundRequestForm
from .models import Booking, Complaint, Notification, RefundRequest, RefundRequestUpdate


@login_required
def create(request, service_id):
    service = get_object_or_404(Service, pk=service_id, is_active=True)
    if request.user.is_provider:
        raise Http404
    form = BookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                booking = Booking(
                    service=service,
                    customer=request.user,
                    provider=service.provider,
                    quoted_price=service.price,
                    **form.cleaned_data,
                )
                booking.full_clean()
                booking.save()
                Notification.objects.create(
                    user=service.provider, message=f"New request for {service.title}."
                )
        except (ValidationError, IntegrityError) as exc:
            form.add_error(None, exc)
        else:
            messages.success(
                request, "Booking request sent. Pay cash when the service is delivered."
            )
            return redirect("bookings:detail", pk=booking.pk)
    return render(request, "bookings/create.html", {"form": form, "service": service})


@login_required
def detail(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related("service", "customer", "provider"), pk=pk
    )
    if request.user not in (booking.customer, booking.provider) and not request.user.is_staff:
        raise Http404
    return render(request, "bookings/detail.html", {"booking": booking})


@login_required
def change_status(request, pk, status):
    booking = get_object_or_404(Booking, pk=pk)
    allowed = (
        {Booking.Status.ACCEPTED, Booking.Status.DECLINED, Booking.Status.COMPLETED}
        if request.user == booking.provider
        else {Booking.Status.CANCELLED} if request.user == booking.customer else set()
    )
    if (
        request.method != "POST"
        or status not in allowed
        or booking.status not in {Booking.Status.PENDING, Booking.Status.ACCEPTED}
    ):
        raise Http404
    booking.status = status
    booking.save(update_fields=["status", "updated_at"])
    recipient = booking.customer if request.user == booking.provider else booking.provider
    Notification.objects.create(
        user=recipient,
        message=f"Booking #{booking.pk} is now {booking.get_status_display().lower()}.",
    )
    messages.success(request, "Booking updated.")
    return redirect("bookings:detail", pk=booking.pk)


@login_required
def complaint_create(request, kind, pk):
    if kind not in ("booking", "order"):
        raise Http404
    target = (
        get_object_or_404(Booking, pk=pk, customer=request.user)
        if kind == "booking"
        else get_object_or_404(
            __import__("orders.models", fromlist=["Order"]).Order, pk=pk, customer=request.user
        )
    )
    form = ComplaintForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        complaint = form.save(commit=False)
        complaint.customer = request.user
        if kind == "booking":
            complaint.booking = target
        else:
            complaint.order = target
        complaint.save()
        messages.success(request, "Complaint recorded for review.")
        return (
            redirect("bookings:detail", pk=pk)
            if kind == "booking"
            else redirect("orders:detail", pk=pk)
        )
    return render(request, "support/complaint_form.html", {"form": form, "target": target})


@login_required
def refund_create(request, kind, pk):
    if kind not in ("booking", "order"):
        raise Http404
    target = (
        get_object_or_404(Booking, pk=pk, customer=request.user)
        if kind == "booking"
        else get_object_or_404(
            __import__("orders.models", fromlist=["Order"]).Order, pk=pk, customer=request.user
        )
    )
    form = RefundRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        refund = form.save(commit=False)
        refund.customer = request.user
        if kind == "booking":
            refund.booking = target
        else:
            refund.order = target
        refund.save()
        RefundRequestUpdate.objects.create(
            refund_request=refund,
            status=refund.status,
            note="Customer submitted request.",
            changed_by=request.user,
        )
        messages.success(
            request,
            "Refund request recorded. ServiceHub does not guarantee or process refunds automatically.",
        )
        return (
            redirect("bookings:detail", pk=pk)
            if kind == "booking"
            else redirect("orders:detail", pk=pk)
        )
    return render(request, "support/refund_form.html", {"form": form, "target": target})


# Create your views here.
