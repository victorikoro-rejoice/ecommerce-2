from django.db import migrations, models


def create_starter_products(apps, schema_editor):
    Product = apps.get_model("productsystem", "Product")
    if Product.objects.exists():
        return

    Product.objects.bulk_create([
        Product(name="Professional Performance Laptop", description="A premium laptop designed for demanding multitasking, software development, and productivity workflows.", price="1299.99", quantity=10, color="Silver"),
        Product(name="Business 5G Smartphone", description="An advanced 5G smartphone featuring a high-resolution display, professional camera system, and all-day battery life.", price="899.99", quantity=25, color="Graphite"),
        Product(name="Executive Wireless Headphones", description="Wireless over-ear headphones with active noise cancellation, premium audio, and a comfortable ergonomic fit.", price="299.99", quantity=40, color="Black"),
        Product(name="Premium Health Smartwatch", description="A sophisticated smartwatch offering fitness tracking, health monitoring, mobile notifications, and extended battery life.", price="349.99", quantity=20, color="Midnight"),
        Product(name="Professional 11-inch Tablet", description="A versatile 11-inch tablet built for presentations, digital design, online meetings, and mobile productivity.", price="699.99", quantity=15, color="Space Gray"),
    ])


class Migration(migrations.Migration):
    dependencies = [
        ("productsystem", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="product",
            name="color",
            field=models.CharField(default="Red", max_length=50),
        ),
        migrations.AddField(
            model_name="product",
            name="image",
            field=models.ImageField(blank=True, null=True, upload_to="product_images/"),
        ),
        migrations.RunPython(create_starter_products, migrations.RunPython.noop),
    ]
