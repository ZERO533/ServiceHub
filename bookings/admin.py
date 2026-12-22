from django.contrib import admin
from .models import Booking, Complaint, Notification, RefundRequest, RefundRequestUpdate

admin.site.register(Booking)
admin.site.register(Notification)
admin.site.register(Complaint)
admin.site.register(RefundRequest)
admin.site.register(RefundRequestUpdate)

# Register your models here.
