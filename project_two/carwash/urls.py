from django.urls import path

from . import views


app_name = "carwash"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
]
