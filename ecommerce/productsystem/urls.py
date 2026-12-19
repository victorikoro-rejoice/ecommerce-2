from .views import (
    add_to_cart,
    cart_detail,
    checkout,
    order_detail,
    order_history,
    product_create,
    product_delete,
    product_detail,
    product_edit,
    product_list,
    sign_up,
    update_cart,
)
from django.contrib.auth.views import LogoutView
from django.urls import path
from .views import StoreLoginView

urlpatterns = [
    path('', product_list, name='home'),
    path('accounts/signup/', sign_up, name='signup'),
    path(
        'accounts/login/',
        StoreLoginView.as_view(template_name='registration/login.html'),
        name='login',
    ),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('products/', product_list, name='product_list'),
    path('products/create/', product_create, name='product_create'),
    path('products/<int:pk>/', product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', product_delete, name='product_delete'),
    path('cart/', cart_detail, name='cart_detail'),
    path('checkout/', checkout, name='checkout'),
    path('orders/', order_history, name='order_history'),
    path('orders/<int:pk>/', order_detail, name='order_detail'),
    path('cart/add/<int:pk>/', add_to_cart, name='add_to_cart'),
    path('cart/update/<int:pk>/', update_cart, name='update_cart'),
]