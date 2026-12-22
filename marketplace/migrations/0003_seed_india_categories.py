from django.db import migrations

CATEGORIES = [
    ('Home Cleaning', 'home-cleaning'), ('Plumbing', 'plumbing'), ('Electrical Services', 'electrical-services'), ('AC & Appliance Repair', 'ac-appliance-repair'), ('Painting', 'painting'), ('Carpentry', 'carpentry'), ('Beauty & Grooming', 'beauty-grooming'), ('Computer & IT Support', 'computer-it-support'), ('Pest Control', 'pest-control'), ('Moving & Shifting', 'moving-shifting'), ('Food Delivery', 'food-delivery'), ('Grocery Delivery', 'grocery-delivery'), ('Medicine Delivery', 'medicine-delivery'), ('Local Store Shopping', 'local-store-shopping'), ('Parcel Delivery', 'parcel-delivery'), ('Laundry & Dry Cleaning', 'laundry-dry-cleaning'), ('Water Delivery', 'water-delivery'), ('Pet Services', 'pet-services'), ('Vehicle Repair & Maintenance', 'vehicle-repair-maintenance'), ('Education & Home Tutoring', 'education-home-tutoring'), ('Flower & Gift Delivery', 'flower-gift-delivery'), ('Bakery & Cake Delivery', 'bakery-cake-delivery'), ('Meat & Seafood Delivery', 'meat-seafood-delivery'), ('Electronics & Accessories Delivery', 'electronics-accessories-delivery'), ('Stationery & Book Delivery', 'stationery-book-delivery'), ('Furniture Delivery', 'furniture-delivery'), ('Gas Cylinder Delivery', 'gas-cylinder-delivery'), ('Car Wash & Detailing', 'car-wash-detailing'), ('Gardening & Plant Care', 'gardening-plant-care'), ('Event & Party Services', 'event-party-services'),
]

def seed(apps, schema_editor):
    Category = apps.get_model('marketplace', 'Category')
    for name, slug in CATEGORIES:
        Category.objects.get_or_create(slug=slug, defaults={'name': name})

def unseed(apps, schema_editor):
    Category = apps.get_model('marketplace', 'Category')
    Category.objects.filter(slug__in=[slug for _, slug in CATEGORIES]).delete()

class Migration(migrations.Migration):
    dependencies = [('marketplace', '0002_service_minimum_charge_service_pricing_type')]
    operations = [migrations.RunPython(seed, unseed)]
