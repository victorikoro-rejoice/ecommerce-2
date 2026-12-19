from django.db import models
from django.conf import settings

# Create your models here.

class SavedItem(models.Model):

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_items')
    product = models.ForeignKey('productsystem.Product', on_delete=models.CASCADE, related_name='saved_items')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], name='unique_saved_item')
        ]
        ordering = ['-created_at']