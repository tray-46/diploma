from django.urls import path

from . import views
from .apps import BlogConfig

app_name = BlogConfig.name

urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("blog/", views.PostListView.as_view(), name="post-list"),
    path("blog/my/", views.MyPostListView.as_view(), name="my-post-list"),
    path("blog/<int:pk>/", views.PostDetailView.as_view(), name="post-detail"),
    path("blog/my/<int:pk>/", views.MyPostDetailView.as_view(), name="my-post-detail"),
    path("blog/new/", views.PostCreateView.as_view(), name="post-create"),
    path("blog/<int:pk>/edit/", views.PostUpdateView.as_view(), name="post-edit"),
    path("blog/<int:pk>/delete/", views.PostDeleteView.as_view(), name="post-delete"),
    path("blog/<int:pk>/payment/", views.CreatePaymentView.as_view(), name="post-payment"),
    path("webhook/", views.stripe_webhook),
]
