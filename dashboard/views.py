from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from bookings.models import Booking


@login_required
def home(request):
    bookings = (
        request.user.provider_bookings
        if request.user.is_provider
        else request.user.customer_bookings
    ).select_related("service", "customer", "provider")
    from orders.models import Order

    orders = (
        request.user.merchant_orders
        if request.user.is_merchant
        else request.user.deliveries if request.user.is_delivery_partner else request.user.orders
    ).select_related("customer", "merchant", "delivery_partner")
    return render(
        request,
        "dashboard/home.html",
        {
            "bookings": bookings[:8],
            "orders": orders[:8],
            "notifications": request.user.notifications.filter(is_read=False)[:5],
        },
    )


# Create your views here.
