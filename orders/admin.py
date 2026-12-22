from django.contrib import admin
from bookings.models import Notification
from .models import DeliveryAssignment, Order, OrderItem, Product

admin.site.register(Product)
admin.site.register(OrderItem)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "merchant",
        "delivery_partner",
        "total",
        "status",
        "created_at",
    )
    list_filter = ("status", "payment_method")
    search_fields = ("id", "customer__username", "merchant__username")


@admin.register(DeliveryAssignment)
class DeliveryAssignmentAdmin(admin.ModelAdmin):
    list_display = ("order", "delivery_partner", "assigned_at")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        order = obj.order
        order.delivery_partner = obj.delivery_partner
        order.status = Order.Status.ASSIGNED
        order.save(update_fields=["delivery_partner", "status", "updated_at"])
        Notification.objects.create(
            user=obj.delivery_partner, message=f"You have been assigned order #{order.pk}."
        )
        Notification.objects.create(
            user=order.customer,
            message=f"A delivery partner has been assigned to order #{order.pk}.",
        )


# Register your models here.
