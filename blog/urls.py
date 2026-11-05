from django.urls import path

from . import views
from .apps import BlogConfig

app_name = BlogConfig.name

urlpatterns = [
    path("index/", views.IndexView.as_view(), name="index"),
]