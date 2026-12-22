from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Service(models.Model):
    class PricingType(models.TextChoices):
        FIXED = "fixed", "Fixed price"
        HOURLY = "hourly", "Per hour"
        DISTANCE = "distance", "Per km"
        WEIGHT = "weight", "Per kg"
        AREA = "area", "Per sq ft"
        QUANTITY = "quantity", "Per item"
        DAILY = "daily", "Per day"
        QUOTE = "quote", "Custom quotation"

    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="services"
    )
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="services")
    title = models.CharField(max_length=140)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    pricing_type = models.CharField(
        max_length=16, choices=PricingType.choices, default=PricingType.FIXED
    )
    minimum_charge = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], default=0
    )
    duration_minutes = models.PositiveIntegerField(default=60)
    city = models.CharField(max_length=80)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["category", "city", "is_active"])]

    def __str__(self):
        return self.title


class Review(models.Model):
    booking = models.OneToOneField(
        "bookings.Booking", on_delete=models.CASCADE, related_name="review"
    )
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rating}/5: {self.booking.service}"


# Create your models here.
