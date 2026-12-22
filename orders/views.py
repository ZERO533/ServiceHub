from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import DeliveryPartnerProfile
from bookings.models import Notification
from .forms import OrderForm, ProductForm
from .models import DeliveryAssignment, Order, OrderItem, Product


def products(request):
    items = Product.objects.filter(is_available=True).select_related("merchant", "category")
    category = request.GET.get("category")
    if category:
        items = items.filter(category__slug=category)
    return render(request, "orders/products.html", {"products": items})


@login_required
def product_create(request):
    if not request.user.is_merchant:
        raise Http404
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.merchant = request.user
        item.save()
        messages.success(request, "Product added.")
        return redirect("orders:products")
    return render(request, "orders/product_form.html", {"form": form})


@login_required
def create_order(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_available=True)
    if request.user.is_merchant or request.user.is_delivery_partner:
        raise Http404
    form = OrderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = Order.objects.create(
                customer=request.user,
                merchant=product.merchant,
                delivery_address=form.cleaned_data["delivery_address"],
                delivery_pin_code=form.cleaned_data["delivery_pin_code"],
                notes=form.cleaned_data["notes"],
            )
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=form.cleaned_data["quantity"],
                unit_price=product.unit_price,
            )
            order.recalculate()
            order.save(update_fields=["subtotal", "total"])
            Notification.objects.create(
                user=product.merchant, message=f"New order #{order.pk} needs confirmation."
            )
        messages.success(request, "Order placed. Cash on delivery applies.")
        return redirect("orders:detail", pk=order.pk)
    return render(request, "orders/create.html", {"form": form, "product": product})


@login_required
def detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related("merchant", "customer", "delivery_partner").prefetch_related(
            "items__product"
        ),
        pk=pk,
    )
    if (
        request.user not in (order.customer, order.merchant, order.delivery_partner)
        and not request.user.is_staff
    ):
        raise Http404
    return render(request, "orders/detail.html", {"order": order})


@login_required
def merchant_confirm(request, pk):
    order = get_object_or_404(Order, pk=pk, merchant=request.user)
    if request.method != "POST" or order.status != Order.Status.PENDING:
        raise Http404
    order.status = Order.Status.CONFIRMED
    order.save(update_fields=["status", "updated_at"])
    Notification.objects.create(user=order.customer, message=f"Order #{order.pk} was confirmed.")
    messages.success(request, "Order confirmed; an administrator can assign delivery.")
    return redirect("orders:detail", pk=pk)


@login_required
def delivery_availability(request):
    if not request.user.is_delivery_partner:
        raise Http404
    profile, _ = DeliveryPartnerProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        profile.is_available = not profile.is_available
        profile.save(update_fields=["is_available"])
        messages.success(request, "Availability updated.")
    return redirect("dashboard:home")
