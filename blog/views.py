import os
from typing import Any

import stripe
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import redirect_to_login
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView, ListView, TemplateView
from django.views.generic.edit import CreateView, DeleteView, UpdateView

from blog.forms import PostForm
from blog.models import Payment, Post
from blog.services import create_checkout_session

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


# Create your views here.
class IndexView(TemplateView):
    template_name = "index.html"

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if request.user.is_authenticated:
            return redirect("blog:post-list")
        return super().dispatch(request, *args, **kwargs)


class PostListView(ListView):
    model = Post
    paginate_by = 4

    def get_queryset(self) -> QuerySet[Post]:
        return Post.objects.all().order_by("-created_at")


class MyPostListView(LoginRequiredMixin, ListView):
    model = Post
    template_name = "blog/my_post_list.html"
    paginate_by = 4

    def get_queryset(self) -> QuerySet[Post]:
        return Post.objects.all().filter(author=self.request.user).order_by("-created_at")


class PostDetailView(DetailView):
    model = Post

    def check_payment(self):
        user = self.request.user
        if user.is_authenticated:
            return Payment.objects.filter(user=user.pk, post=self.object.pk, is_success=True).exists()
        return False

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page"] = self.request.GET.get("page", 1)
        post = self.object

        is_paid = False
        if post.price > 0:
            is_paid = self.check_payment()
            context["is_paid"] = is_paid

        if self.request.user == post.author or post.price == 0:
            context["author_or_paid"] = True
        elif is_paid:
            context["author_or_paid"] = True
        else:
            context["author_or_paid"] = False

        return context


class MyPostDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Post
    template_name = "blog/my_post_detail.html"

    def test_func(self) -> bool:
        obj = self.get_object()
        return obj.author == self.request.user

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page"] = self.request.GET.get("page", 1)

        return context


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    success_url = reverse_lazy("blog:my-post-list")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page"] = self.request.GET.get("page", 1)
        return context

    def form_valid(self, form: PostForm) -> HttpResponse:
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm

    def test_func(self) -> bool:
        obj = self.get_object()
        return obj.author == self.request.user

    def get_success_url(self) -> str:
        return reverse("blog:my-post-detail", kwargs={"pk": self.object.pk})


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    success_url = reverse_lazy("blog:my-post-list")

    def test_func(self) -> bool:
        obj = self.get_object()
        return obj.author == self.request.user


class CreatePaymentView(LoginRequiredMixin, View):
    def handle_no_permission(self):
        post_id = self.kwargs["pk"]
        redirect_url = reverse("blog:post-detail", kwargs={"pk": post_id})
        return redirect_to_login(redirect_url, self.get_login_url(), self.get_redirect_field_name())

    def post(self, request, *args, **kwargs):
        post_id = self.kwargs["pk"]
        post = get_object_or_404(Post, pk=post_id)
        user_id = request.user.id
        post_url = request.build_absolute_uri(reverse("blog:post-detail", kwargs={"pk": post_id}))

        checkout_session = create_checkout_session(user_id, post, post_url)

        Payment.objects.create(user_id=user_id, post=post, checkout_session=checkout_session.id)

        return redirect(checkout_session.url, code=300)


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
    endpoint_secret = "sk_test_CLI"
    event = None

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)
    except (ValueError, stripe.error.SignatureVerificationError) as e:
        return HttpResponse({"error": str(e)}, status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        session_id = session.get("id")

        if session_id:
            try:
                Payment.objects.filter(checkout_session=session_id).update(is_success=True)
            except Payment.DoesNotExist:
                pass

    return HttpResponse(status=200)
