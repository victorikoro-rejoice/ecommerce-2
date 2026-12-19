"""
URL configuration for ecommerce project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from productsystem.views import (
    StorePasswordResetCompleteView,
    StorePasswordResetConfirmView,
    StorePasswordResetDoneView,
    StorePasswordResetView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('saved/', include('savedItem.urls')),
    path('', include('productsystem.urls')),
    path(
        'accounts/password_reset/',
        StorePasswordResetView.as_view(),
        name='password_reset',
    ),
    path(
        'accounts/password_reset/done/',
        StorePasswordResetDoneView.as_view(),
        name='password_reset_done',
    ),
    path(
        'accounts/reset/<uidb64>/<token>/',
        StorePasswordResetConfirmView.as_view(),
        name='password_reset_confirm',
    ),
    path(
        'accounts/reset/done/',
        StorePasswordResetCompleteView.as_view(),
        name='password_reset_complete',
    ),
    path('accounts/', include('django.contrib.auth.urls')),
]  

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
