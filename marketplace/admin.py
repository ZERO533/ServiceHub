from django.contrib import admin
from .models import Category, Review, Service

admin.site.register(Category)
admin.site.register(Service)
admin.site.register(Review)

# Register your models here.
