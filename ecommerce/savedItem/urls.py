from django.urls import path

from .views import remove_saved_item, save_item, saved_items_view


urlpatterns = [
    path('', saved_items_view, name='saved_items'),
    path('add/<int:product_id>/', save_item, name='save_item'),
    path('remove/<int:product_id>/', remove_saved_item, name='remove_saved_item'),
]
