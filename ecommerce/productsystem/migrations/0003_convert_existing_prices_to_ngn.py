from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations


USD_TO_NGN_RATE = Decimal("1369.025872")


def convert_existing_prices_to_ngn(apps, schema_editor):
    Product = apps.get_model("productsystem", "Product")
    for product in Product.objects.all().iterator():
        product.price = (product.price * USD_TO_NGN_RATE).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
        product.save(update_fields=["price"])


class Migration(migrations.Migration):
    dependencies = [
        ("productsystem", "0002_product_color_product_image"),
    ]

    operations = [
        migrations.RunPython(convert_existing_prices_to_ngn, migrations.RunPython.noop),
    ]
